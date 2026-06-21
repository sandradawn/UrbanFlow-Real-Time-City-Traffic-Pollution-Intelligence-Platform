import sqlite3
import pandas as pd
import json
import os
import logging
import yaml
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DBHandler:
    """
    Handles database connections. Falls back to SQLite and JSON/CSV if
    PostgreSQL or MongoDB are unavailable (or not configured).
    """
    def __init__(self, config_path="config.yaml"):
        self.config = self._load_config(config_path)
        self.db_type = self.config.get("database", {}).get("type", "sqlite")
        self.db_path = self.config.get("database", {}).get("sqlite_path", "data/urbanflow.db")
        
        # Ensure data directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self._connect()

    def _load_config(self, config_path):
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.warning(f"Could not load config from {config_path}. Using default settings. Error: {e}")
            return {}

    def _connect(self):
        if self.db_type == "sqlite":
            try:
                self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
                logger.info(f"Connected to SQLite database at {self.db_path}")
            except sqlite3.Error as e:
                logger.error(f"Error connecting to SQLite database: {e}")
        else:
            logger.warning(f"Database type '{self.db_type}' not fully implemented yet. Falling back to SQLite.")
            self.db_type = "sqlite"
            self.db_path = "data/urbanflow.db"
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)

    def execute_query(self, query, params=None):
        """Execute a query that doesn't return data (e.g., CREATE, INSERT, UPDATE)."""
        if not self.conn:
            logger.error("No database connection.")
            return False
        
        try:
            cursor = self.conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            logger.error(f"Error executing query: {e}\nQuery: {query}")
            return False

    def init_db(self, schema_path="src/database/schema.sql"):
        """Initialize the database with the provided schema file."""
        if not self.conn:
            logger.error("No database connection.")
            return False
            
        try:
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
                
            cursor = self.conn.cursor()
            cursor.executescript(schema_sql)
            self.conn.commit()
            logger.info(f"Successfully initialized database with schema from {schema_path}")
            return True
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            return False

    def fetch_data(self, query, params=None, as_dataframe=True):
        """Fetch data from the database."""
        if not self.conn:
            logger.error("No database connection.")
            return None
            
        try:
            if as_dataframe:
                if params:
                    # pandas read_sql expects params as a list or tuple
                    return pd.read_sql_query(query, self.conn, params=params)
                else:
                    return pd.read_sql_query(query, self.conn)
            else:
                cursor = self.conn.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching data: {e}\nQuery: {query}")
            return None

    def insert_dataframe(self, df, table_name, if_exists='append'):
        """Insert a pandas DataFrame into a table."""
        if not self.conn:
            logger.error("No database connection.")
            return False
            
        try:
            df.to_sql(table_name, self.conn, if_exists=if_exists, index=False)
            logger.info(f"Successfully inserted {len(df)} rows into {table_name}.")
            return True
        except Exception as e:
            logger.error(f"Error inserting dataframe to {table_name}: {e}")
            return False

    def close(self):
        """Close the database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed.")

# Singleton instance for easy import
db = None

def get_db():
    global db
    if db is None:
        db = DBHandler()
    return db

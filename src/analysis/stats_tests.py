import pandas as pd
from scipy import stats
import logging
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__name__), '../..')))

from src.database.db_handler import get_db

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StatisticalAnalysis:
    def __init__(self):
        self.db = get_db()
        
    def run_tests(self):
        logger.info("Running Statistical Hypothesis Tests")
        
        df = self.db.fetch_data("SELECT * FROM model_features")
        if df.empty:
            logger.error("No data found for statistical analysis.")
            return False
            
        # 1. T-Test: Is traffic significantly higher on weekdays vs weekends?
        weekdays = df[df['is_weekend'] == 0]['vehicle_count'].dropna()
        weekends = df[df['is_weekend'] == 1]['vehicle_count'].dropna()
        
        t_stat, p_val = stats.ttest_ind(weekdays, weekends, equal_var=False)
        
        logger.info(f"T-Test (Weekday vs Weekend Traffic): T-stat={t_stat:.4f}, p-value={p_val:.4e}")
        if p_val < 0.05:
            logger.info("Result: Significant difference in traffic volume between weekdays and weekends.")
        else:
            logger.info("Result: No significant difference.")
            
        # 2. Pearson Correlation: AQI vs Vehicle Count
        corr, p_val = stats.pearsonr(df['vehicle_count'].dropna(), df['aqi'].dropna())
        
        logger.info(f"Pearson Correlation (Traffic vs AQI): r={corr:.4f}, p-value={p_val:.4e}")
        if p_val < 0.05:
            logger.info("Result: Significant linear relationship between traffic and AQI.")
            
        # 3. ANOVA: AQI differences across locations
        locations = df['location_id'].unique()
        location_aqis = [df[df['location_id'] == loc]['aqi'].dropna() for loc in locations]
        
        f_stat, p_val = stats.f_oneway(*location_aqis)
        
        logger.info(f"ANOVA (AQI across locations): F-stat={f_stat:.4f}, p-value={p_val:.4e}")
        if p_val < 0.05:
            logger.info("Result: Significant difference in AQI across different city locations.")
            
        return True

if __name__ == "__main__":
    analysis = StatisticalAnalysis()
    analysis.run_tests()

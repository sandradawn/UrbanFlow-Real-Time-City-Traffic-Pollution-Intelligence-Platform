# R Statistical Analysis Script for UrbanFlow
# This script assumes that the data is provided in a CSV format, normally exported from the DB.

# Load necessary library
if (!require(stats)) {
  install.packages("stats")
}

args <- commandArgs(trailingOnly = TRUE)
if (length(args) == 0) {
  stop("Please provide the path to the dataset CSV file.")
}

data_path <- args[1]
cat("Loading data from:", data_path, "\n")

# Load data
df <- read.csv(data_path)

# Ensure necessary columns are present
required_cols <- c("vehicle_count", "aqi", "is_weekend", "location_id")
if (!all(required_cols %in% names(df))) {
  stop("Missing required columns in dataset.")
}

cat("--- Statistical Analysis Results ---\n\n")

# 1. T-Test (Weekday vs Weekend Traffic)
cat("1. T-Test: Is traffic significantly different on weekends vs weekdays?\n")
weekdays <- df$vehicle_count[df$is_weekend == 0]
weekends <- df$vehicle_count[df$is_weekend == 1]

t_test_result <- t.test(weekdays, weekends, var.equal = FALSE)
print(t_test_result)

# 2. Linear Regression (AQI as a function of Traffic)
cat("\n2. Linear Regression: Can Traffic Volume predict AQI?\n")
lm_model <- lm(aqi ~ vehicle_count, data=df)
summary_lm <- summary(lm_model)
print(summary_lm)

# 3. ANOVA (AQI differences across locations)
cat("\n3. ANOVA: Is there a significant difference in AQI across different locations?\n")
anova_result <- aov(aqi ~ as.factor(location_id), data=df)
summary_aov <- summary(anova_result)
print(summary_aov)

cat("\nAnalysis Complete.\n")

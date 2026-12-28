# Machine Learning & Forecasting Pipeline

## 1. Preprocessing (`ml/preprocessing/cleaner.py`)
- Normalizes dates to daily UTC buckets, fills missing calendar days with `0.0`, and optionally clips extreme outliers using IQR bounds.

## 2. Feature Engineering (`ml/feature_engineering/timeseries_features.py`)
- Generates `trend_idx`, `day_of_week`, `day_of_month`, `month`, `is_weekend`, `lag_1`, `lag_7`, `roll_mean_7`, and `roll_std_7` using only past observations.

## 3. Chronological Split & Evaluation (`ml/forecasting/pipeline.py`, `ml/evaluation/metrics.py`)
- Enforces strict chronological 80/20 train/test split (`train_end < test_start`) to prevent data leakage.
- Computes MAE, RMSE, and MAPE (skipping zero-actual divisions).
- Supports **Linear Regression**, **Random Forest**, **Gradient Boosting**, **ARIMA**, and **Exponential Smoothing** over 7-, 30-, and 90-day horizons with 95% prediction intervals.

## 4. RFM Customer Segmentation (`ml/segmentation/rfm.py`)
- Computes Recency (days), Frequency (order count), and Monetary (total spend) and classifies customers into Champions, Loyal Customers, Potential Loyalists, New Customers, At-Risk Customers, Hibernating Customers, and Lost Customers.

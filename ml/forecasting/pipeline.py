from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA

from ml.evaluation.metrics import compute_regression_metrics
from ml.feature_engineering.timeseries_features import FEATURE_COLUMNS, build_time_series_features
from ml.preprocessing.cleaner import prepare_daily_series

SUPPORTED_ALGORITHMS = {
    "linear_regression",
    "random_forest",
    "gradient_boosting",
    "arima",
    "exponential_smoothing",
}


@dataclass
class ForecastOutput:
    algorithm: str
    metrics: dict[str, float | None]
    train_start: str
    train_end: str
    test_start: str
    test_end: str
    backtest: list[dict]
    predictions: list[dict]
    preprocessing_report: dict
    artifact_path: str | None = None


def _build_sklearn_model(algorithm: str):
    if algorithm == "linear_regression":
        return LinearRegression()
    if algorithm == "random_forest":
        return RandomForestRegressor(n_estimators=120, max_depth=8, random_state=42)
    if algorithm == "gradient_boosting":
        return GradientBoostingRegressor(n_estimators=120, learning_rate=0.08, max_depth=4, random_state=42)
    raise ValueError(f"Unsupported sklearn algorithm: {algorithm}")


def run_forecast_pipeline(
    records: list[dict],
    algorithm: str = "random_forest",
    horizon_days: int = 30,
    artifact_dir: Path | None = None,
    model_tag: str = "forecast_model",
) -> ForecastOutput:
    if algorithm not in SUPPORTED_ALGORITHMS:
        raise ValueError(f"Unsupported algorithm '{algorithm}'. Choose from {sorted(SUPPORTED_ALGORITHMS)}")

    cleaned, prep_report = prepare_daily_series(records)
    if len(cleaned) < 14:
        raise ValueError("Insufficient historical data: at least 14 days of history are required for forecasting.")

    # Chronological train/test split (80% train, 20% test, minimum 3 test points)
    test_size = max(3, int(len(cleaned) * 0.2))
    split_idx = len(cleaned) - test_size
    train_df = cleaned.iloc[:split_idx].copy()
    test_df = cleaned.iloc[split_idx:].copy()

    residual_std = 0.0
    fitted_obj = None

    if algorithm in {"linear_regression", "random_forest", "gradient_boosting"}:
        featured_all = build_time_series_features(cleaned)
        train_feat = featured_all.iloc[:split_idx]
        test_feat = featured_all.iloc[split_idx:]

        model = _build_sklearn_model(algorithm)
        model.fit(train_feat[FEATURE_COLUMNS], train_feat["y"])
        test_preds = np.clip(model.predict(test_feat[FEATURE_COLUMNS]), 0.0, None)
        residual_std = float(np.std(test_feat["y"].values - test_preds)) if len(test_preds) > 1 else 0.0

        # Refit on full cleaned history for future horizon generation
        full_model = _build_sklearn_model(algorithm)
        full_model.fit(featured_all[FEATURE_COLUMNS], featured_all["y"])
        fitted_obj = full_model

        history = cleaned.copy()
        future_rows = []
        last_date = history["ds"].max()
        for step in range(1, horizon_days + 1):
            next_date = last_date + pd.Timedelta(days=step)
            next_row = pd.DataFrame([{"ds": next_date, "y": 0.0}])
            temp = pd.concat([history, next_row], ignore_index=True)
            temp_feat = build_time_series_features(temp)
            x_next = temp_feat.iloc[[-1]][FEATURE_COLUMNS]
            pred_val = float(max(0.0, full_model.predict(x_next)[0]))
            margin = 1.96 * residual_std * np.sqrt(1 + step / max(horizon_days, 1))
            history = pd.concat([history, pd.DataFrame([{"ds": next_date, "y": pred_val}])], ignore_index=True)
            future_rows.append(
                {
                    "forecast_date": next_date.strftime("%Y-%m-%d"),
                    "predicted_value": round(pred_val, 2),
                    "lower_bound": round(max(0.0, pred_val - margin), 2),
                    "upper_bound": round(pred_val + margin, 2),
                }
            )
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            y_train = train_df["y"].values
            y_test = test_df["y"].values
            if algorithm == "arima":
                model = ARIMA(y_train, order=(1, 1, 1)).fit(method_kwargs={"method": "bfgs"})
                test_preds = np.clip(model.forecast(steps=len(y_test)), 0.0, None)
                full_fit = ARIMA(cleaned["y"].values, order=(1, 1, 1)).fit(method_kwargs={"method": "bfgs"})
                forecast_res = full_fit.get_forecast(steps=horizon_days)
                mean_fc = np.clip(forecast_res.predicted_mean, 0.0, None)
                conf_int = forecast_res.conf_int(alpha=0.05)
                fitted_obj = full_fit
                future_rows = []
                last_date = cleaned["ds"].max()
                for step in range(horizon_days):
                    next_date = last_date + pd.Timedelta(days=step + 1)
                    pred_val = float(mean_fc[step])
                    lb = float(max(0.0, conf_int[step, 0]))
                    ub = float(max(pred_val, conf_int[step, 1]))
                    future_rows.append(
                        {
                            "forecast_date": next_date.strftime("%Y-%m-%d"),
                            "predicted_value": round(pred_val, 2),
                            "lower_bound": round(lb, 2),
                            "upper_bound": round(ub, 2),
                        }
                    )
            else:
                seasonal = "add" if len(y_train) >= 14 else None
                seasonal_periods = 7 if seasonal else None
                model = ExponentialSmoothing(
                    y_train,
                    trend="add",
                    seasonal=seasonal,
                    seasonal_periods=seasonal_periods,
                ).fit(optimized=True)
                test_preds = np.clip(model.forecast(len(y_test)), 0.0, None)
                residual_std = float(np.std(y_test - test_preds)) if len(test_preds) > 1 else 0.0

                full_seasonal = "add" if len(cleaned) >= 14 else None
                full_fit = ExponentialSmoothing(
                    cleaned["y"].values,
                    trend="add",
                    seasonal=full_seasonal,
                    seasonal_periods=7 if full_seasonal else None,
                ).fit(optimized=True)
                mean_fc = np.clip(full_fit.forecast(horizon_days), 0.0, None)
                fitted_obj = full_fit
                future_rows = []
                last_date = cleaned["ds"].max()
                for step in range(horizon_days):
                    next_date = last_date + pd.Timedelta(days=step + 1)
                    pred_val = float(mean_fc[step])
                    margin = 1.96 * residual_std * np.sqrt(1 + (step + 1) / max(horizon_days, 1))
                    future_rows.append(
                        {
                            "forecast_date": next_date.strftime("%Y-%m-%d"),
                            "predicted_value": round(pred_val, 2),
                            "lower_bound": round(max(0.0, pred_val - margin), 2),
                            "upper_bound": round(pred_val + margin, 2),
                        }
                    )

    metrics = compute_regression_metrics(test_df["y"].values, test_preds)
    backtest = [
        {
            "date": row["ds"].strftime("%Y-%m-%d"),
            "actual_value": round(float(row["y"]), 2),
            "predicted_value": round(float(pred), 2),
        }
        for (_, row), pred in zip(test_df.iterrows(), test_preds, strict=False)
    ]

    saved_path = None
    if artifact_dir is not None and fitted_obj is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)
        file_path = artifact_dir / f"{model_tag}_{algorithm}.pkl"
        with file_path.open("wb") as fh:
            pickle.dump(fitted_obj, fh)
        saved_path = str(file_path)

    return ForecastOutput(
        algorithm=algorithm,
        metrics=metrics,
        train_start=train_df["ds"].min().strftime("%Y-%m-%d"),
        train_end=train_df["ds"].max().strftime("%Y-%m-%d"),
        test_start=test_df["ds"].min().strftime("%Y-%m-%d"),
        test_end=test_df["ds"].max().strftime("%Y-%m-%d"),
        backtest=backtest,
        predictions=future_rows,
        preprocessing_report=prep_report,
        artifact_path=saved_path,
    )

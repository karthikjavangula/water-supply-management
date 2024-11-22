import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib

# Load pre-trained model
MODEL_PATH = "water_usage_forecast_model_with_blocks.pkl"
model = joblib.load(MODEL_PATH)

# Configuration constants
PUMP_CAPACITY_PER_HOUR = 10000  # Liters
MAX_PUMP_RUNTIME = 12  # Hours
TANK_CAPACITY = {"freshwater": 20000, "treated_water": 3000}  # Liters
DAILY_CONSUMPTION_LIMIT = {"freshwater": 58000, "treated_water": 7000}  # Liters


def predict_daily_usage(input_data: pd.DataFrame) -> pd.DataFrame:
    """
    Predicts daily water usage for all blocks based on input data.

    Parameters:
        input_data (pd.DataFrame): Features for prediction (e.g., temperature, rainfall, block_id).
        
    Returns:
        pd.DataFrame: Predictions for `fresh_water_usage` and `treated_water_usage` for each block.
    """
    predictions = model.predict(input_data)
    input_data["fresh_water_usage_pred"] = predictions[:, 0]
    input_data["treated_water_usage_pred"] = predictions[:, 1]
    return input_data


def generate_pump_schedule(predicted_data: pd.DataFrame) -> pd.DataFrame:
    """
    Generates a pump schedule to meet daily water demands while respecting constraints.

    Parameters:
        predicted_data (pd.DataFrame): Predicted daily water usage for all blocks.

    Returns:
        pd.DataFrame: Pump schedule with pump allocations and runtimes for each block.
    """
    schedule = []
    for _, row in predicted_data.iterrows():
        block = row["block_id"]
        fresh_demand = row["fresh_water_usage_pred"]
        treated_demand = row["treated_water_usage_pred"]

        # Calculate runtime required to fulfill fresh and treated water demands
        fresh_runtime = min(fresh_demand / PUMP_CAPACITY_PER_HOUR, MAX_PUMP_RUNTIME)
        treated_runtime = min(treated_demand / PUMP_CAPACITY_PER_HOUR, MAX_PUMP_RUNTIME)

        schedule.append({
            "block_id": block,
            "fresh_runtime_hours": round(fresh_runtime, 2),
            "treated_runtime_hours": round(treated_runtime, 2)
        })
    return pd.DataFrame(schedule)


def simulate_day(predicted_data: pd.DataFrame) -> pd.DataFrame:
    """
    Simulates a day in the water distribution system, updating tank levels.

    Parameters:
        predicted_data (pd.DataFrame): Predicted daily water usage and initial tank levels.

    Returns:
        pd.DataFrame: Updated tank levels and statuses for the end of the day.
    """
    results = []
    for _, row in predicted_data.iterrows():
        block = row["block_id"]
        fresh_start = row["fresh_tank_start"]
        treated_start = row["treated_tank_start"]
        fresh_usage = row["fresh_water_usage_pred"]
        treated_usage = row["treated_water_usage_pred"]

        # Update tank levels based on usage and pump refill during the day
        fresh_end = max(fresh_start - fresh_usage + TANK_CAPACITY["freshwater"] * 0.5, 0)
        treated_end = max(treated_start - treated_usage + TANK_CAPACITY["treated_water"] * 0.5, 0)

        results.append({
            "block_id": block,
            "fresh_tank_end": round(fresh_end, 2),
            "treated_tank_end": round(treated_end, 2)
        })
    return pd.DataFrame(results)


def detect_anomalies(predicted_data: pd.DataFrame) -> pd.DataFrame:
    """
    Detects anomalies in water usage predictions (e.g., unusually high usage).

    Parameters:
        predicted_data (pd.DataFrame): Predicted daily water usage.

    Returns:
        pd.DataFrame: Blocks flagged for anomalies.
    """
    anomalies = predicted_data[
        (predicted_data["fresh_water_usage_pred"] > DAILY_CONSUMPTION_LIMIT["freshwater"]) |
        (predicted_data["treated_water_usage_pred"] > DAILY_CONSUMPTION_LIMIT["treated_water"])
    ]
    anomalies["anomaly_reason"] = anomalies.apply(
        lambda row: "High Freshwater Usage" if row["fresh_water_usage_pred"] > DAILY_CONSUMPTION_LIMIT["freshwater"] else
                    "High Treated Water Usage", axis=1)
    return anomalies


def conservation_mode(input_data: pd.DataFrame) -> pd.DataFrame:
    """
    Implements stricter water distribution schedules during emergencies.

    Parameters:
        input_data (pd.DataFrame): Daily water usage and predictions.

    Returns:
        pd.DataFrame: Adjusted water allocation and schedule under conservation mode.
    """
    input_data["fresh_water_usage_pred"] *= 0.75  # Reduce fresh water usage by 25%
    input_data["treated_water_usage_pred"] *= 0.75  # Reduce treated water usage by 25%
    return generate_pump_schedule(input_data)


def summarize_day(predicted_data: pd.DataFrame) -> None:
    """
    Summarizes the day's water distribution statistics.

    Parameters:
        predicted_data (pd.DataFrame): Predicted daily water usage and final tank levels.
    """
    total_fresh_usage = predicted_data["fresh_water_usage_pred"].sum()
    total_treated_usage = predicted_data["treated_water_usage_pred"].sum()
    print(f"Total Fresh Water Usage: {total_fresh_usage:.2f} Liters")
    print(f"Total Treated Water Usage: {total_treated_usage:.2f} Liters")
    print(f"Average Fresh Water Usage per Block: {total_fresh_usage / len(predicted_data):.2f} Liters")
    print(f"Average Treated Water Usage per Block: {total_treated_usage / len(predicted_data):.2f} Liters")

import pandas as pd
import random

# Define constants for blocks and water usage limits
BLOCKS = [f"Block{chr(65 + i)}" for i in range(22)]  # BlockA to BlockV
FRESH_WATER_LIMIT = 58000  # liters
TREATED_WATER_LIMIT = 7000  # liters #STP
FRESH_WATER_TANK_SIZE = 20000  # liters
TREATED_WATER_TANK_SIZE = 3000  # liters

# Seasonal base water usage adjustments (liters/day)
SEASONAL_BASE_USAGE = {
    1: 0.95, 2: 0.95, 3: 1.05, 4: 1.10, 5: 1.15, 6: 1.10,
    7: 1.00, 8: 0.95, 9: 0.90, 10: 0.90, 11: 0.85, 12: 0.85
}  # Higher in summer, lower in winter

# Function to simulate daily water usage based on weather and season
def generate_block_data(block_id, weather_row):
    temperature = weather_row["temperature_c"]
    rainfall = weather_row["rainfall_mm"]
    month = pd.to_datetime(weather_row["date"]).month

    # Base fresh water usage
    base_usage = random.uniform(0.9, 1.1) * FRESH_WATER_LIMIT * SEASONAL_BASE_USAGE[month]

    # Adjustments based on temperature and rainfall
    temp_factor = (temperature - 25) * 0.015  # 1.5% adjustment per °C deviation from 25°C
    rainfall_factor = -rainfall * 0.01        # 1% reduction per mm of rainfall

    # Final fresh water usage
    fresh_water_usage = base_usage * (1 + temp_factor + rainfall_factor)
    fresh_water_usage = min(fresh_water_usage, FRESH_WATER_LIMIT)

    # Treated water usage (unchanged logic)
    treated_water_usage = random.uniform(0.8, 1.0) * TREATED_WATER_LIMIT * (1 - rainfall * 0.01)
    treated_water_usage = min(treated_water_usage, TREATED_WATER_LIMIT)

    # Tank levels at the start of the day
    fresh_tank_start = random.uniform(0.4, 1.0) * FRESH_WATER_TANK_SIZE
    treated_tank_start = random.uniform(0.4, 1.0) * TREATED_WATER_TANK_SIZE

    # Simulated tank end levels after refills and usage
    fresh_tank_end = random.uniform(0.3, 0.8) * FRESH_WATER_TANK_SIZE
    treated_tank_end = random.uniform(0.3, 0.8) * TREATED_WATER_TANK_SIZE

    return {
        "block_id": block_id,
        "date": weather_row["date"],
        "fresh_water_usage": fresh_water_usage,
        "treated_water_usage": treated_water_usage,
        "fresh_tank_start": fresh_tank_start,
        "fresh_tank_end": fresh_tank_end,
        "treated_tank_start": treated_tank_start,
        "treated_tank_end": treated_tank_end,
        "temperature_c": temperature,
        "rainfall_mm": rainfall,
        "month": month  # Added for better interpretability
    }

# Generate mock dataset
def generate_mock_data(weather_data):
    mock_data = []
    for _, weather_row in weather_data.iterrows():
        for block in BLOCKS:
            mock_data.append(generate_block_data(block, weather_row))
    return pd.DataFrame(mock_data)

# Load weather data and generate dataset
weather_data = pd.read_csv("weather_data2.csv")
mock_df = generate_mock_data(weather_data)

# Save mock dataset to CSV
mock_df.to_csv("2024_data_updated.csv", index=False)

print("Updated mock dataset saved to '2024_data_updated.csv'")

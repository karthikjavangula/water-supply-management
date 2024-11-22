from meteostat import Point, Daily
from datetime import datetime
import pandas as pd

# Define location (rounded latitude and longitude for SBIOA Unity Enclave in Chennai)
location = Point(12.8365, 80.1718, 10)  # Altitude ~ sea level

# Define date range for 2023
start_date = datetime(2023, 1, 1)
end_date = datetime(2023, 12, 31)

# Fetch daily weather data
weather_data = Daily(location, start_date, end_date)
weather_df = weather_data.fetch()

# Reset index for easier handling and select relevant columns
weather_df.reset_index(inplace=True)
weather_df = weather_df[["time", "tavg", "prcp"]]  # Average temperature and precipitation

# Rename columns for clarity
weather_df.rename(columns={
    "time": "date",
    "tavg": "temperature_c",  # Average temperature in Celsius
    "prcp": "rainfall_mm"     # Precipitation in mm
}, inplace=True)

# Fill any missing values (if present)
weather_df.fillna({"temperature_c": weather_df["temperature_c"].mean(),
                   "rainfall_mm": 0}, inplace=True)

# Show the first few rows of the weather data
print(weather_df.head())

# Save the weather data to a CSV file
weather_df.to_csv("weather_data2.csv", index=False)

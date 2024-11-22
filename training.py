import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import joblib

# Load training data (2023)
train_data = pd.read_csv("2023_data.csv")

# Generate test data (January 2024)
# Note: Generate `test_data` with the same mock generation code used earlier for 2023.
test_data = pd.read_csv("2024_data.csv")  # Replace with actual generated file

# Feature engineering: Add month and block ID encoding
def prepare_data(df):
    # Extract month from date
    df["month"] = pd.to_datetime(df["date"]).dt.month
    
    # One-hot encode block_id and add to features
    block_encoded = pd.get_dummies(df["block_id"], prefix="block")
    
    # Select features
    X = pd.concat([
        df[["temperature_c", "rainfall_mm", "month"]],
        block_encoded
    ], axis=1)
    
    # Extract target variables
    y = df[["fresh_water_usage", "treated_water_usage"]]
    return X, y

# Prepare training and testing data
X_train, y_train = prepare_data(train_data)
X_test, y_test = prepare_data(test_data)

# Train the model
model = RandomForestRegressor(random_state=42)
model.fit(X_train, y_train)

# Save the model
joblib.dump(model, "water_usage_forecast_model_with_blocks.pkl")

# Predict on test data
y_pred = model.predict(X_test)

# Evaluate the model
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Mean Absolute Error: {mae}")
print(f"R² Score: {r2}")

# Plot Actual vs. Predicted for 7 days
days = range(7)  # First 7 days
plt.figure(figsize=(10, 6))

# Fresh water predictions
plt.plot(days, y_test["fresh_water_usage"].iloc[:7], label="Actual Fresh Water Usage", marker='o')
plt.plot(days, y_pred[:7, 0], label="Predicted Fresh Water Usage", linestyle='--', marker='x')

# Treated water predictions
plt.plot(days, y_test["treated_water_usage"].iloc[:7], label="Actual Treated Water Usage", marker='o')
plt.plot(days, y_pred[:7, 1], label="Predicted Treated Water Usage", linestyle='--', marker='x')

plt.title("Actual vs Predicted Water Usage (7 Days)")
plt.xlabel("Days")
plt.ylabel("Water Usage (Liters)")
plt.legend()
plt.grid()
plt.show()

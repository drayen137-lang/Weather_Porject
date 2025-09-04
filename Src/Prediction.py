import pandas as pd
from sklearn.linear_model import LinearRegression

# -----------------------------
# 1️⃣ Load cleaned hourly data
# -----------------------------
file_path = r"C:\Users\rayen\Desktop\First\Model.xlsx"
hourly_df = pd.read_excel(file_path, sheet_name='HourlyWeather')

# Ensure it's sorted by datetime
hourly_df = hourly_df.sort_values('DateTime')

# -----------------------------
# 2️⃣ Create lag features
# -----------------------------
hourly_df['temp_1h'] = hourly_df['Temp_C'].shift(1)
hourly_df['temp_2h'] = hourly_df['Temp_C'].shift(2)
hourly_df['temp_3h'] = hourly_df['Temp_C'].shift(3)

# Drop rows with missing lag features
hourly_df = hourly_df.dropna()

# -----------------------------
# 3️⃣ Prepare features & target
# -----------------------------
features = ['temp_1h', 'temp_2h', 'temp_3h']
target = 'Temp_C'

X = hourly_df[features]
y = hourly_df[target]

# -----------------------------
# 4️⃣ Train the model
# -----------------------------
model = LinearRegression()
model.fit(X, y)

# -----------------------------
# 5️⃣ Forecast next 24 hours
# -----------------------------
future_predictions = []
last_row = hourly_df.iloc[-1].copy()

for _ in range(24):
    # DataFrame with proper column names to avoid warnings
    features_input = pd.DataFrame(
        [[last_row['temp_1h'], last_row['temp_2h'], last_row['temp_3h']]],
        columns=features
    )
    next_temp = model.predict(features_input)[0]
    future_predictions.append(next_temp)
    
    # Shift lag features
    last_row['temp_3h'] = last_row['temp_2h']
    last_row['temp_2h'] = last_row['temp_1h']
    last_row['temp_1h'] = next_temp

# Create datetime index for forecast
future_datetimes = pd.date_range(start=hourly_df['DateTime'].iloc[-1], periods=24, freq='h')

# -----------------------------
# 6️⃣ Save forecast to Excel
# -----------------------------
future_results = pd.DataFrame({
    'DateTime': future_datetimes,
    'Forecast_Temp_C': future_predictions
})

output_file = r"C:\Users\rayen\Desktop\First\WeatherForecast.xlsx"
future_results.to_excel(output_file, index=False)

print("✅ Forecast saved to:", output_file)
print("Next 24-hour temperature predictions:")
print(future_results)

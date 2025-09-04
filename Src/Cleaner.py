import requests
import pandas as pd
from datetime import datetime, timedelta

def GetData():
    # Your API key
    api_key = "f6bf246e8d0643caaf8125625251708"
    city = "Tunis"
    days = 400 

    weather_data = []

    for i in range(days):
        date = (datetime.today() - timedelta(days=i)).strftime('%Y-%m-%d')
        url = f"http://api.weatherapi.com/v1/history.json?key={api_key}&q={city}&dt={date}"
        
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if 'forecast' in data and 'forecastday' in data['forecast'] and len(data['forecast']['forecastday']) > 0:
                day_info = data['forecast']['forecastday'][0]['day']
                astro_info = data['forecast']['forecastday'][0]['astro']
                
                for hour in data['forecast']['forecastday'][0]['hour']:
                    weather_data.append({
                        'Date': date,
                        'Time': hour['time'].split(' ')[1],
                        'Temp_C': hour['temp_c'],
                        'FeelsLike_C': hour['feelslike_c'],
                        'DewPoint_C': hour['dewpoint_c'],
                        'Humidity': hour['humidity'],
                        'Precipitation_mm': hour['precip_mm'],
                        'ChanceOfRain': hour.get('chance_of_rain', None),
                        'ChanceOfSnow': hour.get('chance_of_snow', None),
                        'Wind_kph': hour['wind_kph'],
                        'WindGust_kph': hour['gust_kph'],
                        'WindDir': hour['wind_dir'],
                        'Pressure_mb': hour['pressure_mb'],
                        'Cloud': hour['cloud'],
                        'UV': hour['uv'],
                        'Condition': hour['condition']['text'],
                        # Engineered columns
                        'IsRaining': 1 if hour['precip_mm'] > 0 else 0,
                        'HourOfDay': int(hour['time'].split(' ')[1].split(':')[0]),
                        'MaxTemp_C_Day': day_info['maxtemp_c'],
                        'MinTemp_C_Day': day_info['mintemp_c'],
                        'AvgTemp_C_Day': day_info['avgtemp_c'],
                        'Sunrise': astro_info['sunrise'],
                        'Sunset': astro_info['sunset'],
                        'MoonPhase': astro_info['moon_phase'],
                        'MoonIllumination': astro_info['moon_illumination']
                    })
            else:
                print(f"No data available for {date}")
        else:
            print(f"Failed to fetch data for {date}, status code {response.status_code}")

    # Convert to DataFrame and save
    df = pd.DataFrame(weather_data)
    return df



def Converion(df):
    df["Date"] = df["Date"].astype(str)
    df["Time"] = df["Time"].astype(str)

    # Combine into full datetime
    df["DateTime"] = pd.to_datetime(
        df["Date"] + " " + df["Time"], format="%Y-%m-%d %H:%M", errors="coerce"
    )
    df = df.drop(columns=["Date", "Time"])

    # Numeric columns
    num_cols = [
        "Temp_C", "FeelsLike_C", "DewPoint_C", "Humidity",
        "Precipitation_mm", "ChanceOfRain", "ChanceOfSnow",
        "Wind_kph", "WindGust_kph", "Pressure_mb", "Cloud",
        "UV", "IsRaining", "HourOfDay",
        "MaxTemp_C_Day", "MinTemp_C_Day", "AvgTemp_C_Day",
        "MoonIllumination"
    ]
    df[num_cols] = df[num_cols].apply(pd.to_numeric, errors="coerce")

    df['Sunrise'] = pd.to_datetime(df['Sunrise'], format='%I:%M %p').dt.time
    df['Sunset']  = pd.to_datetime(df['Sunset'],  format='%I:%M %p').dt.time

    str_cols = ["Condition", "WindDir", "MoonPhase"]
    df[str_cols] = df[str_cols].astype(str)

    return df




def DropingRows(df): 
    before = df.shape[0] 
    # Drop rows where Date or Time are missing 
    df.dropna(subset=["DateTime"], inplace=True)
    after = df.shape[0]
    print(f"Dropped {before - after} rows due to missing Date/Time.") 
    return df

def Model(df):
    # 1️⃣ Extract Date from DateTime (key for relation)
    df["Date"] = df["DateTime"].dt.date

    # 2️⃣ Daily-level dataframe
    daily_cols = [
        "Date",
        "Sunrise", "Sunset", "MoonPhase", "MoonIllumination",
        "MaxTemp_C_Day", "MinTemp_C_Day", "AvgTemp_C_Day"
    ]
    daily_df = df[daily_cols].drop_duplicates().reset_index(drop=True)

    # 3️⃣ Hourly-level dataframe
    hourly_cols = [
        "Date", "DateTime", "HourOfDay",
        "Temp_C", "FeelsLike_C", "DewPoint_C", "Humidity",
        "Precipitation_mm", "IsRaining", "ChanceOfRain", "ChanceOfSnow",
        "Wind_kph", "WindGust_kph", "WindDir",
        "Pressure_mb", "Cloud", "UV", "Condition"
    ]
    hourly_df = df[hourly_cols].reset_index(drop=True)

    # 4️⃣ Relation (foreign key = Date)
    # Example join → enrich hourly_df with daily info
    merged = hourly_df.merge(daily_df, on="Date", how="left")

    print("Daily-level:", daily_df.shape, "rows")
    print("Hourly-level:", hourly_df.shape, "rows")
    print("Merged (hourly + daily):", merged.shape, "rows")

    filename = r"C:\\Users\\rayen\\Desktop\\First\\Modellllll.xlsx"
    with pd.ExcelWriter(filename, engine="xlsxwriter") as writer:
        daily_df.to_excel(writer, sheet_name="DailyWeather", index=False)
        hourly_df.to_excel(writer, sheet_name="HourlyWeather", index=False)



df=GetData()
df=Converion(df)
df=DropingRows(df)
Model(df)

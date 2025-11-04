import requests
import pandas as pd
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

API_KEY = "c1388c1ee21ea0bfb266ebd925dc3d4c"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
CITIES = ["New York", "Los Angeles", "Chicago", "Houston", "Miami"]

engine = create_engine("postgresql+psycopg2://postgres:root@localhost/integration")

def fetch_weather(city):
    try:
        params = {"q": city, "appid": API_KEY, "units": "metric"}
        response = requests.get(BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()
        return {
            "date": date.today(),
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "source": "OpenWeatherMap"
        }
    except Exception as e:
        print(f"❌ Error fetching weather for {city}: {e}")
        return None

def transform_data(cities):
    records = [fetch_weather(city) for city in cities]
    records = [r for r in records if r is not None]
    df = pd.DataFrame(records)
    print("\n✅ Weather data fetched successfully:")
    print(df)
    return df

def load_to_postgres(df):
    try:
        df.to_sql("weather", engine, if_exists="append", index=False)
        print("\n✅ Weather data loaded successfully into PostgreSQL!")
    except SQLAlchemyError as e:
        print(f"❌ Database error: {e}")

if __name__ == "__main__":
    print("===============================================")
    print("   WEATHER DATA INTEGRATION ETL PIPELINE       ")
    print("===============================================\n")
    df_weather = transform_data(CITIES)
    if not df_weather.empty:
        load_to_postgres(df_weather)

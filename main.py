import sys
import requests
import csv
import time
import os
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("OWM_API_KEY")
CSV_FILE = "data.csv"

print("API KEY:", API_KEY)
def fetch_data():
    """Fetch weather data from OpenWeatherMap API"""
    if not API_KEY:
        print("Error: OWM_API_KEY environment variable not set.")
        sys.exit(1)

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": "17.387140",
        "lon": "78.491684",
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        with open("error.log", "a") as log_file:
            log_file.write(f"{datetime.now()}: {e}\n")
        print("Error fetching data:", e)
        return None


def parse_data(raw_data):
    """Extract required fields from API response"""
    temperature = raw_data["main"]["temp"]
    humidity = raw_data["main"]["humidity"]
    description = raw_data["weather"][0]["description"]

    # API timestamp converted to readable format
    api_timestamp = datetime.fromtimestamp(raw_data["dt"]).strftime("%Y-%m-%d %H:%M:%S")

    return api_timestamp, temperature, humidity, description


def save_to_csv(timestamp, temp, humidity, description):
    """Append data to CSV file"""
    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)

        # Write header only once
        if not file_exists:
            writer.writerow(["Timestamp", "Temperature (°C)", "Humidity (%)", "Description"])

        writer.writerow([timestamp, temp, humidity, description])


def run_logger(delay=60):
    """Main loop to run the logger continuously"""
    print("Weather logger started. Press Ctrl+C to stop.")

    try:
        while True:
            raw_data = fetch_data()

            if raw_data:
                timestamp, temp, humidity, description = parse_data(raw_data)
                save_to_csv(timestamp, temp, humidity, description)

                print(f"[{timestamp}] Logged: {temp}°C, {humidity}%, {description}")

            time.sleep(delay)

    except KeyboardInterrupt:
        print("\nLogging stopped by user.")


if __name__ == "__main__":
    run_logger(60)  # runs every 60 seconds
import os
from datetime import datetime
import csv
import pandas as pd
import requests

def convert_unix_to_readable(unix_time):
    return datetime.utcfromtimestamp(unix_time).strftime('%Y-%m-%d %H:%M:%S')

def fetch_weather_data(api_key, location, start_date, end_date, csv_filepath, log_filepath):
    endpoint = (
        f"https://api.weather.com/v1/location/{location}/observations/historical.json"
        f"?apiKey={api_key}&units=m&startDate={start_date}&endDate={end_date}"
    )

    try:
        response = requests.get(endpoint)
        response.raise_for_status()
        data = response.json().get("observations", [])

        if data:
            for observation in data:
                if 'expire_time_gmt' in observation:
                    observation['expire_time_gmt'] = convert_unix_to_readable(observation['expire_time_gmt'])
                if 'valid_time_gmt' in observation:
                    observation['valid_time_gmt'] = convert_unix_to_readable(observation['valid_time_gmt'])

            keys = data[0].keys()

            try:
                with open(csv_filepath, mode='w', newline='', encoding='utf-8') as csv_file:
                    writer = csv.DictWriter(csv_file, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(data)
                print(f"File written successfully: {csv_filepath}")
            except Exception as e:
                print(f"Error writing file: {csv_filepath}, Error: {e}")

            entry_count = len(data)
            print(f"Data successfully saved to {csv_filepath}")
            print(f"Total entries: {entry_count}")

            try:
                with open(log_filepath, mode='a', newline='', encoding='utf-8') as log_file:
                    log_writer = csv.writer(log_file)
                    log_writer.writerow([csv_filepath, entry_count])
            except Exception as e:
                print(f"Error writing log: {log_filepath}, Error: {e}")
        else:
            print("No data found for the given date range.")
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch data: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

def read_dates_from_excel(excel_filename):
    df = pd.read_excel(excel_filename)
    date_ranges = []
    for _, row in df.iterrows():
        start_date = str(row['Start Date'])
        end_date = str(row['End Date'])
        date_ranges.append((start_date, end_date))
    return date_ranges

if __name__ == "__main__":
    API_KEY = "e1f10a1e78da46f5b10a1e78da96f525"
    LOCATION = "VTCC:9:TH"
    DATES_FILE = 'Dates.xlsx'
    OUTPUT_DIR = os.path.abspath("./wunderground-data")
    LOG_FILE = os.path.abspath("./log.csv")

    # Ensure the output directory exists
    if not os.path.isdir(OUTPUT_DIR):
        print(f"Directory does not exist: {OUTPUT_DIR}. Attempting to create it.")
        try:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            print(f"Directory created: {OUTPUT_DIR}")
        except Exception as e:
            print(f"Failed to create directory: {OUTPUT_DIR}, Error: {e}")
            exit()

    # Debugging output
    print(f"OUTPUT_DIR: {OUTPUT_DIR}")
    print(f"LOG_FILE: {LOG_FILE}")

    date_ranges = read_dates_from_excel(DATES_FILE)

    try:
        with open(LOG_FILE, mode='x', newline='', encoding='utf-8') as log_file:
            log_writer = csv.writer(log_file)
            log_writer.writerow(['Filename', 'Entry Count'])
        print(f"Log file initialized: {LOG_FILE}")
    except FileExistsError:
        print(f"Log file already exists: {LOG_FILE}")

    for start_date, end_date in date_ranges:
        csv_filename = f"weather_data_{start_date}_to_{end_date}.csv"
        csv_filepath = os.path.join(OUTPUT_DIR, csv_filename)

        # Debugging output
        print(f"Processing date range: {start_date} to {end_date}")
        print(f"CSV filepath: {csv_filepath}")

        fetch_weather_data(API_KEY, LOCATION, start_date, end_date, csv_filepath, LOG_FILE)

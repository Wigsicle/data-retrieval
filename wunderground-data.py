from datetime import datetime
import csv
import pandas as pd
import requests

def convert_unix_to_readable(unix_time):
    # Convert Unix timestamp to a readable format
    return datetime.utcfromtimestamp(unix_time).strftime('%Y-%m-%d %H:%M:%S')

def fetch_weather_data(api_key, location, start_date, end_date, csv_filename, log_filename):
    endpoint = (
        f"https://api.weather.com/v1/location/{location}/observations/historical.json"
        f"?apiKey={api_key}&units=m&startDate={start_date}&endDate={end_date}"
    )

    try:
        response = requests.get(endpoint)
        response.raise_for_status()
        data = response.json().get("observations", [])

        if data:
            # Convert 'expire_time_gmt' and 'valid_time_gmt' to readable time
            for observation in data:
                if 'expire_time_gmt' in observation:
                    observation['expire_time_gmt'] = convert_unix_to_readable(observation['expire_time_gmt'])
                if 'valid_time_gmt' in observation:
                    observation['valid_time_gmt'] = convert_unix_to_readable(observation['valid_time_gmt'])

            keys = data[0].keys()

            with open(csv_filename, mode='w', newline='', encoding='utf-8') as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data)

            # Count the number of entries
            entry_count = len(data)
            print(f"Data successfully saved to {csv_filename}")
            print(f"Total entries: {entry_count}")

            # Log the filename and entry count to log.csv
            with open(log_filename, mode='a', newline='', encoding='utf-8') as log_file:
                log_writer = csv.writer(log_file)
                log_writer.writerow([csv_filename, entry_count])

        else:
            print("No data found for the given date range.")
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch data: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

def read_dates_from_excel(excel_filename):
    # Read the Excel file and return a list of date ranges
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

    # Read date ranges from the Excel file
    DATES_FILE = 'Dates.xlsx'
    date_ranges = read_dates_from_excel(DATES_FILE)

    # Log file to track filenames and entry counts
    LOG_FILE = 'log.csv'

    # Check if the log file exists, if not, create it and write header
    try:
        with open(LOG_FILE, mode='x', newline='', encoding='utf-8') as log_file:
            log_writer = csv.writer(log_file)
            log_writer.writerow(['Filename', 'Entry Count'])
    except FileExistsError:
        pass  # File already exists, no need to create a new one

    # Fetch weather data for each date range and save to CSV
    for start_date, end_date in date_ranges:
        csv_filename = f"weather_data_{start_date}_to_{end_date}.csv"
        fetch_weather_data(API_KEY, LOCATION, start_date, end_date, csv_filename, LOG_FILE)

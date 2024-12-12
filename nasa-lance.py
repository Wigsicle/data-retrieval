import os
import requests
from openpyxl import load_workbook

# Function to download the CSV file for each year (MODIS)
def download_modis_data(year, download_folder):
    url = f"https://firms.modaps.eosdis.nasa.gov/data/country/modis/{year}/modis_{year}_Thailand.csv"
    response = requests.get(url)
    
    if response.status_code == 200:
        filename = f"modis_{year}_Thailand.csv"
        file_path = os.path.join(download_folder, filename)
        with open(file_path, 'wb') as file:
            file.write(response.content)
        print(f"File for {year} (MODIS) downloaded successfully.")
    else:
        print(f"Failed to download data for {year} (MODIS). Status code: {response.status_code}")

# Function to download the CSV file for each year (VIIRS S-NPP)
def download_viirs_snpp_data(year, download_folder):
    url = f"https://firms.modaps.eosdis.nasa.gov/data/country/viirs-snpp/{year}/viirs-snpp_{year}_Thailand.csv"
    response = requests.get(url)
    
    if response.status_code == 200:
        filename = f"viirs-snpp_{year}_Thailand.csv"
        file_path = os.path.join(download_folder, filename)
        with open(file_path, 'wb') as file:
            file.write(response.content)
        print(f"File for {year} (VIIRS S-NPP) downloaded successfully.")
    else:
        print(f"Failed to download data for {year} (VIIRS S-NPP). Status code: {response.status_code}")

# Read the years from the Excel file
def read_years_from_excel(file_path):
    wb = load_workbook(file_path)
    sheet = wb.active
    years = []
    
    for row in sheet.iter_rows(min_row=2, max_col=1, values_only=True):
        years.append(row[0])
    
    return years

# Main function
def main():
    # Path to your Excel files
    modis_excel_file_path = "MODIS-Years.xlsx"
    viirs_snpp_excel_file_path = "VIIRS S-NPP-Years.xlsx"
    
    # Read years from the Excel files
    modis_years = read_years_from_excel(modis_excel_file_path)
    viirs_snpp_years = read_years_from_excel(viirs_snpp_excel_file_path)
    
    # Folder to save downloaded files
    modis_download_folder = r"C:\Users\Wigsicle\Documents\GitHub\data-retrieval\NASA-LANCE\MODIS"
    viirs_snpp_download_folder = r"C:\Users\Wigsicle\Documents\GitHub\data-retrieval\NASA-LANCE\VIIRS S-NPP"
    
    # Create the folders if they don't exist
    if not os.path.exists(modis_download_folder):
        os.makedirs(modis_download_folder)
    if not os.path.exists(viirs_snpp_download_folder):
        os.makedirs(viirs_snpp_download_folder)
    
    # Download MODIS data for each year
    for year in modis_years:
        download_modis_data(year, modis_download_folder)
    
    # Download VIIRS S-NPP data for each year
    for year in viirs_snpp_years:
        download_viirs_snpp_data(year, viirs_snpp_download_folder)

if __name__ == "__main__":
    main()

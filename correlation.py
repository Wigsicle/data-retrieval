import pandas as pd
import glob
import os
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns

# Directories
weather_data_path = "./wunderground-data/"
viirs_data_path = "./NASA-LANCE/VIIRS S-NPP/"
modis_data_path = "./NASA-LANCE/MODIS/"

# Function to normalize data
def normalize_data(df, columns):
    scaler = StandardScaler()
    df[columns] = scaler.fit_transform(df[columns])
    return df

# Function to load weather data
def load_weather_data(path):
    weather_files = glob.glob(os.path.join(path, "*.csv"))
    print(f"Number of weather data files: {len(weather_files)}")  # Prints the number of weather files
    weather_df = pd.concat([pd.read_csv(f) for f in weather_files], ignore_index=True)
    weather_df['acq_date'] = pd.to_datetime(weather_df['valid_time_gmt'], format='%Y-%m-%d %H:%M:%S', errors='coerce')
    weather_df = weather_df[['acq_date', 'temp', 'pressure', 'rh', 'dewPt', 'wdir', 'wspd', 'wc', 'uv_index', 'feels_like', 'vis', 'heat_index']]
    print(weather_df['acq_date'].head())  # Prints the first few rows of formatted datetime
    return weather_df

# Function to load fire data (VIIRS and MODIS)
def load_fire_data(path, columns):
    fire_files = glob.glob(os.path.join(path, "*.csv"))
    print(f"Number of fire data files: {len(fire_files)}")  # Prints the number of fire files
    fire_df = pd.concat([pd.read_csv(f) for f in fire_files], ignore_index=True)
    
    # Print columns to debug
    print("Columns in DataFrame before cleaning:", fire_df.columns)

    # Strip spaces from column names
    fire_df.columns = fire_df.columns.str.strip()
    
    # Filter relevant columns
    fire_df = fire_df[columns]
    
    # Ensure acq_time is padded
    fire_df['acq_time'] = fire_df['acq_time'].astype(str).str.zfill(4)
    
    # Combine acq_date and acq_time into a single datetime column
    fire_df['datetime'] = pd.to_datetime(
        fire_df['acq_date'].astype(str) + ' ' +
        fire_df['acq_time'].str[:2] + ':' + fire_df['acq_time'].str[2:], 
        format='%Y-%m-%d %H:%M', errors='coerce'  # Ensuring the format matches and handling errors
    )
    
    # Check for any invalid or missing datetime values
    if fire_df['datetime'].isnull().sum() > 0:
        print(f"Warning: There are {fire_df['datetime'].isnull().sum()} invalid datetime values.")
    
    # Format the datetime into the desired string format (MM/DD/YYYY HH:MM:SS)
    fire_df['formatted_datetime'] = fire_df['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    # Convert 'acq_date' to datetime for merging
    fire_df['acq_date'] = pd.to_datetime(fire_df['formatted_datetime'], errors='coerce')
    
    print(fire_df['acq_date'].head())  # Prints the first few rows of formatted datetime
    
    return fire_df

# Load weather data
try:
    weather_df = load_weather_data(weather_data_path)
    columns_to_normalize_weather = ['temp', 'dewPt', 'heat_index', 'rh', 'pressure', 'vis', 'wc', 'wdir', 'wspd','feels_like', 'uv_index']
    weather_normalized = normalize_data(weather_df, columns_to_normalize_weather)
except Exception as e:
    print(f"Error loading weather data: {e}")

# Load VIIRS fire data
viirs_columns = ['latitude', 'longitude', 'bright_ti5', 'bright_ti4', 'acq_date', 'acq_time', 'frp']

try:
    viirs_df = load_fire_data(viirs_data_path, viirs_columns)
    columns_to_normalize_viirs = ['bright_ti4', 'bright_ti5', 'frp']
    viirs_normalized = normalize_data(viirs_df, columns_to_normalize_viirs)
except Exception as e:
    print(f"Error loading VIIRS data: {e}")

# Load MODIS fire data
modis_columns = ['latitude', 'longitude', 'brightness', 'bright_t31', 'acq_date', 'acq_time', 'frp']

try:
    modis_df = load_fire_data(modis_data_path, modis_columns)
    columns_to_normalize_modis = ['brightness', 'bright_t31', 'frp']
    modis_normalized = normalize_data(modis_df, columns_to_normalize_modis)
except Exception as e:
    print(f"Error loading MODIS data: {e}")

# Merge weather and fire data
def merge_weather_fire(weather_df, fire_df):
    print("Merging Weather and Fire Data...")
    print("Weather Data (first few rows):")
    print(weather_df.head())  # Prints the first few rows of weather data before merge
    print("Fire Data (first few rows):")
    print(fire_df.head())  # Prints the first few rows of fire data before merge

    merged_df = pd.merge(fire_df, weather_df, on='acq_date', how='inner')
    
    print("Merged Data (first few rows):")
    print(merged_df.head())  # Prints the first few rows of the merged data
    return merged_df

# Merge datasets
viirs_merged = merge_weather_fire(weather_normalized, viirs_normalized)
modis_merged = merge_weather_fire(weather_normalized, modis_normalized)

# After merging, print the merged data for further inspection
print("VIIRS Merged Data (first few rows):")
print(viirs_merged.head())

print("MODIS Merged Data (first few rows):")
print(modis_merged.head())

# Calculate correlation
def calculate_correlation_parallel(df, fire_var='brightness', weather_vars=None, method='pearson'):
    if weather_vars is None:
        weather_vars = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    correlations = {}
    with ThreadPoolExecutor() as executor:
        results = executor.map(lambda var: (var, df[fire_var].corr(df[var], method=method)), weather_vars)
        for weather_var, correlation in results:
            correlations[weather_var] = correlation
    return correlations

# Function to plot correlations
def plot_correlations(correlations, title, fire_var='brightness'):
    correlation_df = pd.DataFrame(list(correlations.items()), columns=['Weather Variable', f'{fire_var} Correlation'])
    correlation_df = correlation_df.sort_values(by=f'{fire_var} Correlation', ascending=False)
    
    # Save to CSV
    folder_path = './correlations'
    os.makedirs(folder_path, exist_ok=True)  # Create the folder if it doesn't exist

    file_path = os.path.join(folder_path, f'{dataset_name}_{fire_var}_{method}_correlation_results.csv')
    correlation_df.to_csv(file_path, index=False)

    plt.figure(figsize=(12, 8))
    sns.barplot(x='Weather Variable', y=f'{fire_var} Correlation', data=correlation_df, palette='coolwarm')
    plt.xticks(rotation=90)
    plt.title(title, fontsize=16)
    plt.xlabel('Weather Variables', fontsize=12)
    plt.ylabel(f'{fire_var} Correlation', fontsize=12)
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# Function to plot correlation heatmap
def plot_heatmap(correlation_df, title):
    plt.figure(figsize=(12, 8))
    sns.heatmap(correlation_df, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt='.2f')
    plt.title(title)
    plt.show()

# Create DataFrame from correlation results
def create_correlation_matrix(df, fire_var='bright_t31', weather_vars=None, method='pearson'):
    correlations = []
    if weather_vars is None:
        weather_vars = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    for weather_var in weather_vars:
        if pd.api.types.is_numeric_dtype(df[weather_var]):  # Check if the column is numeric
            correlation = df[fire_var].corr(df[weather_var], method=method)
            correlations.append(correlation)
    correlation_matrix = pd.DataFrame(correlations, columns=[f'{fire_var} Correlation'], index=weather_vars)
    return correlation_matrix

def print_summary(correlations):
    highest_corr = max(correlations, key=correlations.get)
    lowest_corr = min(correlations, key=correlations.get)
    print(f"Highest correlation: {highest_corr} with correlation {correlations[highest_corr]:.2f}")
    print(f"Lowest correlation: {lowest_corr} with correlation {correlations[lowest_corr]:.2f}")

def plot_multiple_heatmaps(correlation_matrices, title):
    fig, axes = plt.subplots(nrows=1, ncols=len(correlation_matrices), figsize=(15, 6))
    for ax, (fire_var, correlation_matrix) in zip(axes, correlation_matrices.items()):
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt='.2f', ax=ax)
        ax.set_title(f"{fire_var} Correlation")
    plt.tight_layout()
    plt.suptitle(title, fontsize=16)
    plt.show()

datasets = {
    "VIIRS": {
        "case1": {"data": viirs_merged, "fire_var": "bright_ti4"},
        "case2": {"data": viirs_merged, "fire_var": "bright_ti5"},
        "case3": {"data": viirs_merged, "fire_var": "frp"}
        },
    "MODIS": {
        "case1": {"data": modis_merged, "fire_var": "brightness"},
        "case2": {"data": modis_merged, "fire_var": "bright_t31"},
        "case3": {"data": modis_merged, "fire_var": "frp"}
    }
}

methods = ["pearson", "kendall", "spearman"]

# Iterate over the datasets and cases
for dataset_name, cases in datasets.items():
    for case_name, dataset_info in cases.items():
        data = dataset_info["data"]
        fire_var = dataset_info["fire_var"]
        
        # Print the dataset and case details
        print(f"{dataset_name} ({case_name}) Correlations (fire_var={fire_var}):")
        
        # Dictionary to store correlation matrices for different methods
        correlation_matrices = {}
        
        for method in methods:
            # Calculate correlations
            correlations = calculate_correlation_parallel(data, fire_var=fire_var, method=method)
            print(f"  {method.capitalize()} Correlations (Parallel):", correlations)

            # Plot correlations
            plot_correlations(correlations, title=f"{dataset_name} ({fire_var}) - {method.capitalize()} Correlations")
            
            # Create and store correlation matrix
            correlation_matrix = create_correlation_matrix(data, fire_var=fire_var, method=method)
            correlation_matrices[method.capitalize()] = correlation_matrix
            
            # Plot individual heatmap
            # plot_heatmap(correlation_matrix, f"{dataset_name} ({fire_var}) - {method.capitalize()} Correlation Heatmap")
            
            # Print summary of correlations
            print_summary(correlations)
        
        # Plot all correlation matrices together
        plot_multiple_heatmaps(correlation_matrices, title=f"{dataset_name} ({fire_var}) - Correlation Heatmaps")


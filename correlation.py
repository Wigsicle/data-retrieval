import pandas as pd
import glob
import os
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns

# Directories
weather_data_path = "./wunderground-data/"
viirs_data_path = "./NASA-LANCE/VIIRS S-NPP/"
modis_data_path = "./NASA-LANCE/MODIS/"

# Function to load weather data
def load_weather_data(path):
    weather_files = glob.glob(os.path.join(path, "*.csv"))
    weather_df = pd.concat([pd.read_csv(f) for f in weather_files], ignore_index=True)
    weather_df['acq_date'] = pd.to_datetime(weather_df['valid_time_gmt']).dt.date
    weather_df = weather_df[['acq_date', 'temp', 'pressure', 'rh', 'dewPt', 'wdir', 'wspd', 'wc', 'uv_index', 'feels_like']]
    return weather_df

# Function to load fire data (VIIRS and MODIS)
def load_fire_data(path, columns, rename_map):
    fire_files = glob.glob(os.path.join(path, "*.csv"))
    fire_df = pd.concat([pd.read_csv(f) for f in fire_files], ignore_index=True)
    fire_df = fire_df[columns]
    fire_df.rename(columns=rename_map, inplace=True)
    fire_df['acq_date'] = pd.to_datetime(fire_df['acq_date']).dt.date
    return fire_df

# Load weather data
weather_df = load_weather_data(weather_data_path)

# Load VIIRS fire data
viirs_columns = ['latitude', 'longitude', 'bright_ti4', 'acq_date', 'frp']
viirs_rename = {'bright_ti4': 'brightness'}
viirs_df = load_fire_data(viirs_data_path, viirs_columns, viirs_rename)

# Load MODIS fire data
modis_columns = ['latitude', 'longitude', 'brightness', 'acq_date', 'frp']
modis_rename = {}
modis_df = load_fire_data(modis_data_path, modis_columns, modis_rename)

# Merge weather and fire data
def merge_weather_fire(weather_df, fire_df):
    merged_df = pd.merge(fire_df, weather_df, on='acq_date', how='inner')
    return merged_df

# Merge datasets
viirs_merged = merge_weather_fire(weather_df, viirs_df)
modis_merged = merge_weather_fire(weather_df, modis_df)

# Calculate correlation
def calculate_correlation(df, fire_var='brightness', weather_vars=None, method='pearson'):
    correlations = {}
    if weather_vars is None:
        weather_vars = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    for weather_var in tqdm(weather_vars, desc="Calculating Correlations"):
        if pd.api.types.is_numeric_dtype(df[weather_var]):  # Check if the column is numeric
            correlation = df[fire_var].corr(df[weather_var], method=method)
            correlations[weather_var] = correlation
    return correlations


# VIIRS correlations
viirs_pearson_correlations = calculate_correlation(viirs_merged, method='pearson')
print("VIIRS Pearson Correlations:", viirs_pearson_correlations)

viirs_kendall_correlations = calculate_correlation(viirs_merged, method='kendall')
print("VIIRS Kendall Correlations:", viirs_kendall_correlations)

viirs_spearman_correlations = calculate_correlation(viirs_merged, method='spearman')
print("VIIRS Spearman Correlations:", viirs_spearman_correlations)

# MODIS correlations
modis_pearson_correlations = calculate_correlation(modis_merged, method='pearson')
print("MODIS Pearson Correlations:", modis_pearson_correlations)

modis_kendall_correlations = calculate_correlation(modis_merged, method='kendall')
print("MODIS Kendall Correlations:", modis_kendall_correlations)

modis_spearman_correlations = calculate_correlation(modis_merged, method='spearman')
print("MODIS Spearman Correlations:", modis_spearman_correlations)


# Function to plot correlations
def plot_correlations(correlations, title, fire_var='brightness'):
    # Convert correlation dictionary to DataFrame
    correlation_df = pd.DataFrame(list(correlations.items()), columns=['Weather Variable', f'{fire_var} Correlation'])
    
    # Sort by correlation values
    correlation_df = correlation_df.sort_values(by=f'{fire_var} Correlation', ascending=False)
    
    # Plot
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Weather Variable', y=f'{fire_var} Correlation', data=correlation_df)
    plt.xticks(rotation=90)
    plt.title(title)
    plt.show()

# Plot VIIRS correlations
plot_correlations(viirs_pearson_correlations, "VIIRS Pearson Correlations")
plot_correlations(viirs_kendall_correlations, "VIIRS Kendall Correlations")
plot_correlations(viirs_spearman_correlations, "VIIRS Spearman Correlations")

# Plot MODIS correlations
plot_correlations(modis_pearson_correlations, "MODIS Pearson Correlations")
plot_correlations(modis_kendall_correlations, "MODIS Kendall Correlations")
plot_correlations(modis_spearman_correlations, "MODIS Spearman Correlations")

# Function to plot correlation heatmap
def plot_heatmap(correlation_df, title):
    plt.figure(figsize=(12, 8))
    sns.heatmap(correlation_df, annot=True, cmap='coolwarm', vmin=-1, vmax=1, fmt='.2f')
    plt.title(title)
    plt.show()

# Create DataFrame from correlation results
def create_correlation_matrix(df, fire_var='brightness', weather_vars=None, method='pearson'):
    correlations = []
    if weather_vars is None:
        weather_vars = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    for weather_var in weather_vars:
        if pd.api.types.is_numeric_dtype(df[weather_var]):  # Check if the column is numeric
            correlation = df[fire_var].corr(df[weather_var], method=method)
            correlations.append(correlation)
    correlation_matrix = pd.DataFrame(correlations, columns=[f'{fire_var} Correlation'], index=weather_vars)
    return correlation_matrix

# VIIRS Correlation Heatmap
viirs_correlation_matrix_pearson = create_correlation_matrix(viirs_merged, method='pearson')
viirs_correlation_matrix_kendall = create_correlation_matrix(viirs_merged, method='kendall')
viirs_correlation_matrix_spearman = create_correlation_matrix(viirs_merged, method='spearman')

plot_heatmap(viirs_correlation_matrix_pearson, "VIIRS Pearson Correlation Heatmap")
plot_heatmap(viirs_correlation_matrix_kendall, "VIIRS Kendall Correlation Heatmap")
plot_heatmap(viirs_correlation_matrix_spearman, "VIIRS Spearman Correlation Heatmap")

# MODIS Correlation Heatmap
modis_correlation_matrix_pearson = create_correlation_matrix(modis_merged, method='pearson')
modis_correlation_matrix_kendall = create_correlation_matrix(modis_merged, method='kendall')
modis_correlation_matrix_spearman = create_correlation_matrix(modis_merged, method='spearman')

plot_heatmap(modis_correlation_matrix_pearson, "MODIS Pearson Correlation Heatmap")
plot_heatmap(modis_correlation_matrix_kendall, "MODIS Kendall Correlation Heatmap")
plot_heatmap(modis_correlation_matrix_spearman, "MODIS Spearman Correlation Heatmap")

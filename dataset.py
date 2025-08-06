import kaggle
import os
import pandas as pd

# Define the dataset identifier and the download path
dataset = 'naserabdullahalam/phishing-email-dataset'
download_path = 'datasets/phishing-email-dataset'

# Create the download directory if it doesn't exist
os.makedirs(download_path, exist_ok=True)

# Download and unzip the dataset
kaggle.api.dataset_download_files(dataset, path=download_path, unzip=True)

print("Dataset downloaded to:", download_path)
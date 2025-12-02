import kagglehub
import shutil
import os

# Download latest version
path = kagglehub.dataset_download("computingvictor/transactions-fraud-datasets")

print("Path to dataset files:", path)

# Define destination directory
script_dir = os.path.dirname(os.path.abspath(__file__))
dest_dir = os.path.join(script_dir, "..", "db")

# Create destination directory if it doesn't exist
os.makedirs(dest_dir, exist_ok=True)

# Copy all files from the downloaded dataset to backend/db
for filename in os.listdir(path):
    src_file = os.path.join(path, filename)
    dest_file = os.path.join(dest_dir, filename)
    if os.path.isfile(src_file):
        shutil.copy2(src_file, dest_file)
        print(f"Copied: {filename} -> {dest_dir}")

print("Dataset saved to backend/db")
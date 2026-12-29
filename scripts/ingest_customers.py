# Import Path from Python's built-in pathlib module.
# Path helps us work with file and folder locations.
from pathlib import Path

# Pandas is used to read, process, and save tabular data.
import pandas as pd

# __file__ represents the location of the current Python script.
# Path(__file__) converts the script location into a Path object.
# .resolve() converts it into an absolute (complete) path.
# .parent gets the folder containing the Python script.
# .parent.parent moves one more folder up to the project root.
# Example: C:\Customer360\scripts\ingest_customers.py
# Result: C:\Customer360
project_dir = Path(__file__).resolve().parent.parent

# Define the location of the source customers.csv file.
# The / operator joins folder and file names when using Path objects.
# Example: C:\Customer360\data\raw\customers.csv
# This line only defines the path; it does not read the file yet.
input_file = project_dir / "data" / "raw" / "customers.csv"

# Define the folder where Bronze layer data will be stored.
# Example: C:\Customer360\data\bronze
output_dir = project_dir / "data" / "bronze"

# Create the Bronze folder if it does not already exist.
# parents=True creates missing parent folders if necessary.
# exist_ok=True prevents an error if the folder already exists.
output_dir.mkdir(parents=True, exist_ok=True)

customers = pd.read_csv(input_file)

print("Customer records:")
print(customers)

print("Total customers:", len(customers))

# Define the complete path for the output CSV file.
# Example: C:\Customer360\data\bronze\customers.csv
output_file = output_dir / "customers.csv"

# Save the customers DataFrame as a CSV file in the Bronze folder.
# to_csv() writes the DataFrame into a CSV file.
# output_file specifies where the CSV should be saved.
# index=False prevents pandas from saving its row index (0, 1, 2...).
# If the output file already exists, it will be overwritten.
customers.to_csv(output_file, index=False)

print("Bronze ingestion completed successfully!")
print("Saved to:", output_file)
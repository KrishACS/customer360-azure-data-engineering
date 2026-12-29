# Import Path from Python's built-in pathlib module.
# Path helps us locate files and folders.
from pathlib import Path

# Import pandas and give it the shorter name 'pd'.
# Pandas is used to read and analyze tabular data.
import pandas as pd


# STEP 1: FIND THE MAIN PROJECT DIRECTORY

# __file__ represents the location of the current Python script.
# Path(__file__) converts the script location into a Path object.
# .resolve() converts it into an absolute path.
# .parent gets the folder containing the Python script.
# .parent.parent moves one more level up to the main project folder.
# This assumes the script is stored one folder below the project root.
project_dir = Path(__file__).resolve().parent.parent


# STEP 2: LOCATE THE OLIST DATASETS

# Define the folder containing the original Olist CSV files.
# The / operator joins folder names when using Path objects.
# Example: C:\EcommerceProject\data\raw\olist
data_dir = project_dir / "data" / "raw" / "olist"


# STEP 3: DEFINE THE LIST OF DATASETS

# Create a Python list containing the names of the 9 CSV files.
# A list stores multiple values in a single variable.
# Each filename is a string (text enclosed in quotation marks).
# The files will be processed in the order listed below.
files = [
    "olist_customers_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv"
]


# STEP 4: LOOP THROUGH EACH DATASET

# A for loop repeats the same operations for every item in a list.
# 'filename' is a variable that stores the current filename.
# During each iteration, Python selects the next file from 'files'.
# This avoids writing the same analysis code 9 separate times.
for filename in files:

    # STEP 5: CREATE THE COMPLETE FILE PATH

    # Combine the Olist data folder with the current filename.
    # Example:
    # C:\EcommerceProject\data\raw\olist\olist_customers_dataset.csv
    file_path = data_dir / filename


    # STEP 6: DISPLAY THE DATASET NAME

    # "\n" inserts a new line in the terminal.
    # "=" * 60 creates a line containing 60 equal signs.
    # These lines make the output easier to read.
    print("\n" + "=" * 60)

    # Display the name of the dataset currently being analyzed.
    print("DATASET:", filename)

    # Print another separator line.
    print("=" * 60)


    # STEP 7: CHECK WHETHER THE FILE EXISTS

    # file_path.exists() checks whether the specified path exists.
    # 'not' reverses the result.
    # If the file does not exist, execute the indented statements.
    if not file_path.exists():

        # Display the location of the missing file.
        print("File not found:", file_path)

        # Skip the remaining code for this file.
        # Continue with the next filename in the for loop.
        continue


    # STEP 8: READ THE CSV FILE

    # pd.read_csv() reads the CSV file into a pandas DataFrame.
    # A DataFrame is a table containing rows and columns.
    # 'df' stores the data from the current CSV file.
    # During the next loop iteration, df is assigned the next dataset.
    df = pd.read_csv(file_path)


    # STEP 9: COUNT ROWS AND COLUMNS

    # len(df) returns the number of rows in the DataFrame.
    # This includes duplicate rows.
    print("Rows:", len(df))

    # df.columns contains the DataFrame's column labels.
    # len(df.columns) counts how many columns are present.
    print("Columns:", len(df.columns))


    # STEP 10: DISPLAY COLUMN NAMES

    # Print a heading before displaying the column names.
    print("\nColumn names:")

    # df.columns returns the column labels.
    # .tolist() converts those labels into a Python list.
    # Example: ['customer_id', 'customer_city', 'customer_state']
    print(df.columns.tolist())


    # STEP 11: CHECK MISSING VALUES

    # Print a heading for the missing-value analysis.
    print("\nMissing values:")

    # df.isnull() checks every cell for missing values.
    # It returns True for missing values and False otherwise.
    # .sum() counts the True values in each column.
    # The result shows the number of missing values per column.
    print(df.isnull().sum())


    # STEP 12: CHECK DUPLICATE ROWS

    # df.duplicated() checks for repeated rows.
    # By default, it compares all columns.
    # It marks the first occurrence as False.
    # Later identical occurrences are marked True.
    # .sum() counts how many rows were marked as duplicates.
    print("\nDuplicate rows:", df.duplicated().sum())


    # STEP 13: DISPLAY SAMPLE RECORDS

    # Print a heading before displaying sample data.
    print("\nSample records:")

    # df.head(3) selects the first 3 rows of the DataFrame.
    # .to_string() converts those rows into a printable text table.
    # index=False hides the pandas row index in the displayed output.
    # This does not modify or delete the index in the DataFrame.
    print(df.head(3).to_string(index=False))
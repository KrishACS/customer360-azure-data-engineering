from pathlib import Path
import pandas as pd

# Locate the main project folder
project_dir = Path(__file__).resolve().parent.parent

# Define Bronze input file
input_file = project_dir / "data" / "bronze" / "customers.csv"

# Define Silver output directory
output_dir = project_dir / "data" / "silver"

# Create Silver folder if it doesn't exist
output_dir.mkdir(parents=True, exist_ok=True)

# Read Bronze customer data
customers = pd.read_csv(input_file)

print("Original customer count:", len(customers))

# Remove duplicate customer records
customers = customers.drop_duplicates(subset=["customer_id"])

print("After duplicate removal:", len(customers))

# Replace missing email values with a placeholder
customers["email"] = customers["email"].fillna("unknown@example.com")

# Standardize customer names
customers["customer_name"] = customers["customer_name"].str.strip().str.title()

# Standardize city names
customers["city"] = customers["city"].str.strip().str.title()

# Save cleaned customer records
output_file = output_dir / "customers_clean.csv"

customers.to_csv(output_file, index=False)

print("Silver transformation completed successfully!")
print(customers)
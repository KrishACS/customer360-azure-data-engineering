# Import PySpark functions for DataFrame transformations
from pyspark.sql import functions as F

def clean_customer_city(df):
    """
    Standardize customer city names.

    Example:
        "  sao paulo  " becomes "Sao Paulo"
    """

    # Remove spaces and standardize capitalization
    df = df.withColumn(
        "customer_city",
        F.initcap(F.trim(F.col("customer_city")))
    )
    # Return the transformed DataFrame
    return df
# Import pytest for automated testing
import pytest

# Import SparkSession for local Spark execution
from pyspark.sql import SparkSession

# Import the function being tested
from customer360.transformations import clean_customer_city


@pytest.fixture(scope="session")
def spark():

    # Create a local Spark session
    session = (
        SparkSession.builder
        .master("local[1]")
        .appName("Customer360Tests")
        .getOrCreate()
    )

    yield session

    session.stop()


def test_clean_customer_city(spark):

    # Create sample customer records
    data = [
        ("C001", "  sao paulo  "),
        ("C002", "rio de janeiro"),
        ("C003", "campinas")
    ]

    # Create a Spark DataFrame
    df = spark.createDataFrame(
        data,
        ["customer_id", "customer_city"]
    )

    # Apply the transformation
    result = clean_customer_city(df)

    # Extract the cleaned city names
    actual = [
        row.customer_city
        for row in result.collect()
    ]

    # Define expected values
    expected = [
        "Sao Paulo",
        "Rio De Janeiro",
        "Campinas"
    ]

    # Compare actual and expected results
    assert actual == expected
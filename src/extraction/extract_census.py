import requests
import polars as pl
import boto3
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

CENSUS_API_KEY = os.getenv("CENSUS_API_KEY")
S3_BUCKET = os.getenv("S3_BUCKET")
S3_PREFIX = os.getenv("S3_PREFIX")
AWS_PROFILE = os.getenv("AWS_PROFILE")

BASE_URL = "https://api.census.gov/data/2022/acs/acs5"

def fetch_census_data():

    variables = "B01003_001E,B19013_001E,B01002_001E"

    params = {
        'get': 'NAME,' + variables,
        'for': 'county:*',
        'key': CENSUS_API_KEY
    }

    try:
        response = requests.get(BASE_URL, params=params)
        response.raise_for_status()

        data = response.json()

        headers = data[0]
        rows = data[1:]

        census = pl.DataFrame(rows, schema=headers, orient='row')

        census = census.rename({
            'B01003_001E': 'total_population',
            'B19013_001E': 'median_household_income',
            'B01002_001E': 'median_age',
            'state': 'state_fips',
            'county': 'county_fips'
        })

        census = census.with_columns(
            pl.concat_str([
                pl.col('state_fips'),
                pl.col('county_fips')
            ]).alias('fips_code')
        )

        print(F"Fetched {len(census)} count records from Census API.")
        return census
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from Census API: {e}")
        return None
    
def upload_to_s3(census):

    print("Uploading data to S3...")

    session = boto3.Session(profile_name=AWS_PROFILE)
    s3_client = session.client('s3')

    timestamp = datetime.now().strftime('%Y%m%d')
    file_name = f"census_data_{timestamp}.csv"
    s3_key = f"{S3_PREFIX}/{file_name}"

    csv_buffer = census.write_csv()

    try:
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=s3_key,
            Body=csv_buffer
        )
        print(f"Successfully uploaded data to s3://{S3_BUCKET}/{s3_key}")
        return s3_key
    
    except Exception as e:
        print(f"Error uploading data to S3: {e}")
        return None
    
def main():

    print("Starting Census data extraction process...")

    census = fetch_census_data()

    if census is not None:

        s3_key = upload_to_s3(census)

        if s3_key:
            print("Census data extraction and upload completed successfully.")
        else:
            print("Census data upload failed.")

    else:
        print("Census data extraction failed.")

if __name__ == "__main__":
    main()
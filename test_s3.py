import boto3

# Specify the profile name
session = boto3.Session(profile_name='kayla.mckenzie')
s3_client = session.client('s3')

# Test: List files in your bucket
bucket = 'de-october-individual-folders'
prefix = 'McKenzie/snowflake_healthcare/raw/'

try:
    response = s3_client.list_objects_v2(Bucket=bucket, Prefix=prefix)
    
    print("✓ Connection successful!")
    print(f"\nFiles found in s3://{bucket}/{prefix}:")
    
    for obj in response.get('Contents', []):
        print(f"  - {obj['Key']}")
        
except Exception as e:
    print(f"✗ Connection failed: {e}")
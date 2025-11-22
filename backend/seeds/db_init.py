import boto3
import botocore
import os
import json

DYNAMO_ENDPOINT = os.getenv("DYNAMO_ENDPOINT", "http://localhost:4566")
dynamodb_client = boto3.client("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
dynamodb_resource = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)

# Table definitions
TABLE_DEFS = [
    {
        "TableName": "TurfUsers",
        "KeySchema": [{"AttributeName": "user_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "user_id", "AttributeType": "S"}],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "TurfActivities",
        "KeySchema": [
            {"AttributeName": "user_id", "KeyType": "HASH"},
            {"AttributeName": "activity_id", "KeyType": "RANGE"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "user_id", "AttributeType": "S"},
            {"AttributeName": "activity_id", "AttributeType": "S"}
        ],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "city_leaderboard",
        "KeySchema": [
            {"AttributeName": "city_id", "KeyType": "HASH"},
            {"AttributeName": "run_id", "KeyType": "RANGE"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "city_id", "AttributeType": "S"},
            {"AttributeName": "run_id", "AttributeType": "S"}
        ],
        "BillingMode": "PAY_PER_REQUEST"
    },
    {
        "TableName": "Cities",
        "KeySchema": [{"AttributeName": "city_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "city_id", "AttributeType": "S"}],
        "BillingMode": "PAY_PER_REQUEST"
    },

    {
        "TableName": "CityLeaderboardSummary",
        "KeySchema": [{"AttributeName": "city_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "city_id", "AttributeType": "S"}],
        "BillingMode": "PAY_PER_REQUEST"
    }


    
]

def create_table(defn):
    try:
        dynamodb_client.create_table(**defn)
        print(f"Created table {defn['TableName']}")
    except botocore.exceptions.ClientError as e:
        if e.response["Error"]["Code"] == "ResourceInUseException":
            print(f"Table {defn['TableName']} already exists")
        else:
            raise e

if __name__ == "__main__":
    print("Initializing DynamoDB tables...")
    for table_def in TABLE_DEFS:
        create_table(table_def)
    print("Done!")

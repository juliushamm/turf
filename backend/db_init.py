import os
import boto3

dynamodb = boto3.client("dynamodb", endpoint_url=os.getenv("DYNAMO_ENDPOINT"))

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
            {"AttributeName": "user_id", "KeyType": "RANGE"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "city_id", "AttributeType": "S"},
            {"AttributeName": "user_id", "AttributeType": "S"}
        ],
        "BillingMode": "PAY_PER_REQUEST"
    }
]

def lambda_handler(event, context):
    for table in TABLE_DEFS:
        try:
            dynamodb.create_table(**table)
            print(f"Created table {table['TableName']}")
        except dynamodb.exceptions.ResourceInUseException:
            print(f"Table {table['TableName']} already exists")
    return {"status": "DynamoDB tables created"}

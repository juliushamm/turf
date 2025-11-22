import os
import boto3
import json

DYNAMO_ENDPOINT = os.getenv("DYNAMO_ENDPOINT", "http://localhost:4566")
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
cities_table = dynamodb.Table(os.environ.get("DDB_CITIES_TABLE", "Cities"))

def lambda_handler(event, context):
    # Scan the Cities table
    response = cities_table.scan()
    cities = [item["city_id"] for item in response.get("Items", [])]

    return {
        "statusCode": 200,
        "body": json.dumps({"cities": cities})
    }

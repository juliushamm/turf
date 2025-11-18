import os
import json
import boto3
from boto3.dynamodb.conditions import Key

DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT")
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
table = dynamodb.Table(os.environ.get("DDB_CITY_TABLE", "city_leaderboard"))

def lambda_handler(event, context):
    city_id = event.get("pathParameters", {}).get("city_id")
    if not city_id:
        return {"statusCode": 400, "body": json.dumps({"error": "Missing city_id"})}

    resp = table.query(KeyConditionExpression=Key("city_id").eq(str(city_id)))
    items = resp.get("Items", [])
    items_sorted = sorted(items, key=lambda x: x.get("total_distance", 0), reverse=True)
    top_20 = items_sorted[:20]
    leaderboard = [
        {
            "user_id": item.get("user_id"),
            "total_distance": item.get("total_distance", 0),
            "total_elevation": item.get("total_elevation", 0),
            "last_activity": item.get("last_activity")
        } for item in top_20
    ]
    return {"statusCode": 200, "body": json.dumps({"city_id": city_id, "leaderboard": leaderboard})}

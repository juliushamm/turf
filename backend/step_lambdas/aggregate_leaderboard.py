import os
import json
import boto3
from boto3.dynamodb.conditions import Key
from collections import defaultdict

DYNAMO_ENDPOINT = os.getenv("DYNAMO_ENDPOINT", "http://localhost:4566")
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
city_table = dynamodb.Table(os.environ.get("DDB_CITY_TABLE", "city_leaderboard"))
summary_table = dynamodb.Table(os.environ.get("DDB_SUMMARY_TABLE", "CityLeaderboardSummary"))

def lambda_handler(event, context):
    city_id = event.get("city_id")
    if not city_id:
        return {"statusCode": 400, "body": json.dumps({"error": "Missing city_id"})}

    # Query raw city leaderboard
    resp = city_table.query(KeyConditionExpression=Key("city_id").eq(city_id))
    items = resp.get("Items", [])

    # Aggregate per user
    user_stats = defaultdict(lambda: {
        "total_distance": 0,
        "total_elevation": 0,
        "last_activity": None
    })

    for item in items:
        uid = item.get("user_id")
        if not uid:
            continue
        user_stats[uid]["total_distance"] += item.get("total_distance", 0)
        user_stats[uid]["total_elevation"] += item.get("total_elevation", 0)
        last = item.get("last_activity")
        if last and (user_stats[uid]["last_activity"] is None or last > user_stats[uid]["last_activity"]):
            user_stats[uid]["last_activity"] = last

    # Top 20
    top_users = sorted(user_stats.items(), key=lambda x: x[1]["total_distance"], reverse=True)[:20]
    leaderboard = [
        {"user_id": uid, **stats} for uid, stats in top_users
    ]

    # Save to summary table
    summary_table.put_item(Item={
        "city_id": city_id,
        "leaderboard": leaderboard
    })

    return {"statusCode": 200, "body": json.dumps({"city_id": city_id, "leaderboard_count": len(leaderboard)})}

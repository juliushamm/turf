import os
import json
import time
import requests
import boto3
from botocore.exceptions import ClientError

DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT")
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)

USERS_TABLE = os.environ.get("DDB_USERS_TABLE", "TurfUsers")
ACTIVITIES_TABLE = os.environ.get("DDB_ACTIVITIES_TABLE", "TurfActivities")
LEADER_TABLE = os.environ.get("DDB_LEADERBOARD_TABLE", "city_leaderboard")

users_table = dynamodb.Table(USERS_TABLE)
activities_table = dynamodb.Table(ACTIVITIES_TABLE)
leader_table = dynamodb.Table(LEADER_TABLE)

STRAVA_CLIENT_ID = os.environ.get("STRAVA_CLIENT_ID")
STRAVA_CLIENT_SECRET = os.environ.get("STRAVA_CLIENT_SECRET")

def refresh_token(refresh_token):
    url = "https://www.strava.com/oauth/token"
    payload = {
        "client_id": STRAVA_CLIENT_ID,
        "client_secret": STRAVA_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token
    }
    return requests.post(url, data=payload).json()

def get_activities(access_token):
    url = "https://www.strava.com/api/v3/athlete/activities"
    r = requests.get(url, headers={"Authorization": f"Bearer {access_token}"}, params={"per_page": 50})
    return r.json()

def save_activity_and_update_leaderboard(user_id, act):
    activity_id = str(act["id"])
    # attempt to insert activity (ignore if exists)
    try:
        activities_table.put_item(
            Item={
                "user_id": str(user_id),
                "activity_id": activity_id,
                "distance": act.get("distance", 0),
                "elevation": act.get("total_elevation_gain", 0),
                "start_date": act.get("start_date"),
                "city_id": str(act.get("city_id")) if act.get("city_id") else None
            },
            ConditionExpression="attribute_not_exists(activity_id)"
        )
    except ClientError as e:
        if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise

    # update leaderboard entry if city_id present
    city_id = act.get("city_id")
    if city_id:
        try:
            leader_table.update_item(
                Key={"city_id": str(city_id), "user_id": str(user_id)},
                UpdateExpression="""
                    ADD total_distance :d, total_elevation :e
                """,
                ExpressionAttributeValues={
                    ":d": act.get("distance", 0),
                    ":e": act.get("total_elevation_gain", 0)
                }
            )
            # update last_activity if later - we set unconditionally to simplify
            leader_table.update_item(
                Key={"city_id": str(city_id), "user_id": str(user_id)},
                UpdateExpression="SET last_activity = :t",
                ExpressionAttributeValues={":t": act.get("start_date")}
            )
        except ClientError:
            # ignore leaderboard update errors for now
            pass

def lambda_handler(event, context):
    users = users_table.scan().get("Items", [])
    results = []
    for user in users:
        user_id = user["user_id"]
        access_token = user.get("access_token")
        refresh_token_val = user.get("refresh_token")
        expires_at = int(user.get("expires_at", 0))

        if time.time() > expires_at:
            refreshed = refresh_token(refresh_token_val)
            access_token = refreshed.get("access_token")
            refresh_token_val = refreshed.get("refresh_token")
            users_table.update_item(
                Key={"user_id": user_id},
                UpdateExpression="SET access_token=:a, refresh_token=:r, expires_at=:e",
                ExpressionAttributeValues={":a": access_token, ":r": refresh_token_val, ":e": int(refreshed.get("expires_at", time.time()))}
            )

        activities = get_activities(access_token)
        for act in activities:
            save_activity_and_update_leaderboard(user_id, act)

        results.append({"user_id": user_id, "activities_fetched": len(activities)})
    return {"statusCode": 200, "body": json.dumps({"message": "Leaderboard updated", "results": results})}

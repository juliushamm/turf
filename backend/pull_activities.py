import os
import json
import time
import requests
import boto3
import uuid
from decimal import Decimal

# Environment
STRAVA_CLIENT_ID = os.environ["STRAVA_CLIENT_ID"]
STRAVA_CLIENT_SECRET = os.environ["STRAVA_CLIENT_SECRET"]
STRAVA_REDIRECT_URI = os.environ.get("STRAVA_REDIRECT_URI", "http://localhost:3000/callback")
DDB_USERS_TABLE = os.environ.get("DDB_USERS_TABLE", "TurfUsers")
DDB_ACTIVITIES_TABLE = os.environ.get("DDB_ACTIVITIES_TABLE", "TurfActivities")
DDB_LEADERBOARD_TABLE = os.environ.get("DDB_LEADERBOARD_TABLE", "city_leaderboard")
DDB_CITIES_TABLE = os.environ.get("DDB_CITIES_TABLE", "Cities")
DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT")

# DynamoDB
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
users_table = dynamodb.Table(DDB_USERS_TABLE)
activities_table = dynamodb.Table(DDB_ACTIVITIES_TABLE)
leaderboard_table = dynamodb.Table(DDB_LEADERBOARD_TABLE)
cities_table = dynamodb.Table(DDB_CITIES_TABLE)

# Strava API
STRAVA_TOKEN_URL = "https://www.strava.com/oauth/token"
STRAVA_ACTIVITIES_URL = "https://www.strava.com/api/v3/athlete/activities"

# ----------------- Helper Functions -----------------
def refresh_token(user):
    payload = {
        "client_id": STRAVA_CLIENT_ID,
        "client_secret": STRAVA_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": user["refresh_token"]
    }
    resp = requests.post(STRAVA_TOKEN_URL, data=payload).json()
    if "access_token" in resp:
        users_table.update_item(
            Key={"user_id": user["user_id"]},
            UpdateExpression="SET access_token=:a, refresh_token=:r, expires_at=:e",
            ExpressionAttributeValues={
                ":a": resp["access_token"],
                ":r": resp["refresh_token"],
                ":e": int(resp["expires_at"])
            }
        )
        user["access_token"] = resp["access_token"]
    return user

def fetch_activities(access_token, after=None):
    activities = []
    page = 1
    while True:
        params = {"per_page": 50, "page": page}
        if after:
            params["after"] = after
        headers = {"Authorization": f"Bearer {access_token}"}
        resp = requests.get(STRAVA_ACTIVITIES_URL, headers=headers, params=params)
        if resp.status_code != 200:
            break
        data = resp.json()
        if not data:
            break
        activities.extend(data)
        page += 1
    return activities

def get_city_for_coords(lat, lng):
    """Return city_id if coordinates fall within any city bounds"""
    cities = cities_table.scan().get("Items", [])
    for city in cities:
        bounds = json.loads(city["bounds"])
        if bounds["min_lat"] <= lat <= bounds["max_lat"] and bounds["min_lng"] <= lng <= bounds["max_lng"]:
            return city["city_id"]
    return None

# ----------------- Lambda Handler -----------------
def lambda_handler(event, context):
    users = users_table.scan().get("Items", [])
    for user in users:
        # Refresh token if expired
        if int(time.time()) > int(user.get("expires_at", 0)):
            user = refresh_token(user)
        
        # Pull last 7 days of activities
        seven_days_ago = int(time.time()) - 7*24*3600
        activities = fetch_activities(user["access_token"], after=seven_days_ago)
        
        for act in activities:
            # 1. Store in TurfActivities
            activities_table.put_item(
                Item={
                    "user_id": str(user["user_id"]),
                    "activity_id": str(act["id"]),
                    "distance": Decimal(str(act["distance"])),
                    "elevation": Decimal(str(act["total_elevation_gain"])),
                    "timestamp": act["start_date"],
                    "name": act["name"]
                }
            )
            
            # 2. Determine city
            lat, lng = act.get("start_latitude"), act.get("start_longitude")
            city_id = get_city_for_coords(lat, lng)
            if city_id:
                # Insert run into leaderboard
                run_id = str(uuid.uuid4())
                leaderboard_table.put_item(
                    Item={
                        "city_id": city_id,
                        "run_id": run_id,
                        "user_id": user["user_id"],
                        "club_id": user.get("club_id", "club_1"),
                        "distance": Decimal(str(act["distance"])),
                        "elevation": Decimal(str(act["total_elevation_gain"])),
                        "timestamp": act["start_date"]
                    }
                )
                print(f"Added run {run_id} for user {user['user_id']} in city {city_id}")
                
    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"Processed {len(users)} users"})
    }

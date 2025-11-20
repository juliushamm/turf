import boto3
import os
import json
import random
import uuid
from decimal import Decimal

DYNAMO_ENDPOINT = os.getenv("DYNAMO_ENDPOINT", "http://localhost:4566")

dynamodb_resource = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
users_table = dynamodb_resource.Table("TurfUsers")
leaderboard_table = dynamodb_resource.Table("city_leaderboard")
cities_table = dynamodb_resource.Table("Cities")

# Seed cities
SEED_CITIES = [
    {
        "city_id": "miami",
        "name": "Miami",
        "bounds": {"min_lat": 25.70, "max_lat": 25.85, "min_lng": -80.30, "max_lng": -80.15}
    },
    {
        "city_id": "tampa",
        "name": "Tampa",
        "bounds": {"min_lat": 27.90, "max_lat": 28.05, "min_lng": -82.55, "max_lng": -82.45}
    }
]

# Seed users
NUM_USERS = 10
SEED_USERS = [{"user_id": f"user_{i+1}", "club_id": f"club_{random.randint(1,3)}"} for i in range(NUM_USERS)]

def clear_table(table):
    """Scan and delete all items in a DynamoDB table"""
    print(f"Clearing table {table.name}...")
    response = table.scan(ProjectionExpression="#k", ExpressionAttributeNames={"#k": "user_id"})
    items = response.get("Items", [])

    # Special handling for city_leaderboard since its sort key is run_id
    if table.name == "city_leaderboard":
        response = table.scan()
        items = response.get("Items", [])
        for item in items:
            table.delete_item(
                Key={
                    "city_id": item["city_id"],
                    "run_id": item["run_id"]
                }
            )
    else:
        for item in items:
            table.delete_item(Key={"user_id": item["user_id"]})
    print(f"Cleared {len(items)} items from {table.name}")

def seed_cities():
    for city in SEED_CITIES:
        cities_table.put_item(
            Item={
                "city_id": city["city_id"],
                "name": city["name"],
                "bounds": json.dumps(city["bounds"])
            }
        )
        print(f"Seeded city {city['name']}")

def seed_users():
    for user in SEED_USERS:
        users_table.put_item(Item=user)
        print(f"Seeded user {user['user_id']} with club {user['club_id']}")

def seed_leaderboard(num_runs_per_user=5):
    for city in SEED_CITIES:
        for user in SEED_USERS:
            runs_to_create = random.randint(1, num_runs_per_user)
            for _ in range(runs_to_create):
                run_id = str(uuid.uuid4())
                total_distance = Decimal(str(round(random.uniform(3000, 10000),2)))  # meters
                total_elevation = Decimal(str(round(random.uniform(20, 200),2)))      # meters
                leaderboard_table.put_item(
                    Item={
                        "city_id": city["city_id"],
                        "run_id": run_id,
                        "user_id": user["user_id"],
                        "club_id": user["club_id"],
                        "total_distance": total_distance,
                        "total_elevation": total_elevation
                    }
                )
                print(f"Seeded run {run_id} for {user['user_id']} in {city['city_id']} distance={total_distance}m elevation={total_elevation}m")

if __name__ == "__main__":
    # Optional: clear tables before seeding
    clear_table(users_table)
    clear_table(leaderboard_table)

    print("Seeding cities...")
    seed_cities()
    print("Seeding users...")
    seed_users()
    print("Seeding city_leaderboard with runs...")
    seed_leaderboard(num_runs_per_user=5)
    print("Done!")

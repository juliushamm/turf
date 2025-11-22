import boto3
import botocore
import os
import json
from decimal import Decimal

DYNAMO_ENDPOINT = os.getenv("DYNAMO_ENDPOINT", "http://localhost:4566")
dynamodb_client = boto3.client("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
dynamodb_resource = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)

# Extended table definitions with territory system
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
    },
    # NEW: Clubs table
    {
        "TableName": "Clubs",
        "KeySchema": [{"AttributeName": "club_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [{"AttributeName": "club_id", "AttributeType": "S"}],
        "BillingMode": "PAY_PER_REQUEST"
    },
    # NEW: Neighborhoods/Territories table
    {
        "TableName": "Neighborhoods",
        "KeySchema": [
            {"AttributeName": "city_id", "KeyType": "HASH"},
            {"AttributeName": "neighborhood_id", "KeyType": "RANGE"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "city_id", "AttributeType": "S"},
            {"AttributeName": "neighborhood_id", "AttributeType": "S"}
        ],
        "BillingMode": "PAY_PER_REQUEST"
    },
    # NEW: Territory control tracking
    {
        "TableName": "TerritoryControl",
        "KeySchema": [
            {"AttributeName": "neighborhood_id", "KeyType": "HASH"},
            {"AttributeName": "week", "KeyType": "RANGE"}
        ],
        "AttributeDefinitions": [
            {"AttributeName": "neighborhood_id", "AttributeType": "S"},
            {"AttributeName": "week", "AttributeType": "S"}
        ],
        "BillingMode": "PAY_PER_REQUEST"
    }
]

def create_table(defn):
    try:
        dynamodb_client.create_table(**defn)
        print(f"✓ Created table {defn['TableName']}")
    except botocore.exceptions.ClientError as e:
        if e.response["Error"]["Code"] == "ResourceInUseException":
            print(f"⊙ Table {defn['TableName']} already exists")
        else:
            raise e

def seed_miami_data():
    """Seed initial data for Miami"""
    print("\nSeeding Miami data...")
    
    # Seed Clubs
    clubs_table = dynamodb_resource.Table("Clubs")
    clubs = [
        {
            "club_id": "club_1",
            "name": "Miami Runners",
            "city_id": "miami",
            "color": "#f97316",
            "member_count": Decimal("234"),
            "total_runs": Decimal("1038"),
            "territories_controlled": Decimal("6")
        },
        {
            "club_id": "club_2",
            "name": "Ocean Striders",
            "city_id": "miami",
            "color": "#3b82f6",
            "member_count": Decimal("198"),
            "total_runs": Decimal("876"),
            "territories_controlled": Decimal("4")
        },
        {
            "club_id": "club_3",
            "name": "Sunshine Squad",
            "city_id": "miami",
            "color": "#eab308",
            "member_count": Decimal("156"),
            "total_runs": Decimal("654"),
            "territories_controlled": Decimal("3")
        }
    ]
    
    for club in clubs:
        try:
            clubs_table.put_item(Item=club)
            print(f"  ✓ Added club: {club['name']}")
        except Exception as e:
            print(f"  ✗ Error adding club {club['name']}: {e}")
    
    # Seed Neighborhoods
    neighborhoods_table = dynamodb_resource.Table("Neighborhoods")
    neighborhoods = [
        {
            "city_id": "miami",
            "neighborhood_id": "wynwood",
            "name": "Wynwood",
            "x": Decimal("30"),
            "y": Decimal("40"),
            "bounds": json.dumps({
                "min_lat": 25.7989,
                "max_lat": 25.8149,
                "min_lng": -80.2046,
                "max_lng": -80.1906
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "brickell",
            "name": "Brickell",
            "x": Decimal("45"),
            "y": Decimal("55"),
            "bounds": json.dumps({
                "min_lat": 25.7467,
                "max_lat": 25.7717,
                "min_lng": -80.1997,
                "max_lng": -80.1847
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "south_beach",
            "name": "South Beach",
            "x": Decimal("70"),
            "y": Decimal("70"),
            "bounds": json.dumps({
                "min_lat": 25.7617,
                "max_lat": 25.7917,
                "min_lng": -80.1397,
                "max_lng": -80.1247
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "coral_gables",
            "name": "Coral Gables",
            "x": Decimal("25"),
            "y": Decimal("75"),
            "bounds": json.dumps({
                "min_lat": 25.7006,
                "max_lat": 25.7506,
                "min_lng": -80.2896,
                "max_lng": -80.2546
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "coconut_grove",
            "name": "Coconut Grove",
            "x": Decimal("35"),
            "y": Decimal("80"),
            "bounds": json.dumps({
                "min_lat": 25.7006,
                "max_lat": 25.7356,
                "min_lng": -80.2646,
                "max_lng": -80.2346
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "midtown",
            "name": "Midtown",
            "x": Decimal("40"),
            "y": Decimal("35"),
            "bounds": json.dumps({
                "min_lat": 25.8049,
                "max_lat": 25.8199,
                "min_lng": -80.2046,
                "max_lng": -80.1896
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "design_district",
            "name": "Design District",
            "x": Decimal("35"),
            "y": Decimal("30"),
            "bounds": json.dumps({
                "min_lat": 25.8099,
                "max_lat": 25.8249,
                "min_lng": -80.2046,
                "max_lng": -80.1896
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "little_havana",
            "name": "Little Havana",
            "x": Decimal("20"),
            "y": Decimal("60"),
            "bounds": json.dumps({
                "min_lat": 25.7617,
                "max_lat": 25.7867,
                "min_lng": -80.2296,
                "max_lng": -80.2096
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "edgewater",
            "name": "Edgewater",
            "x": Decimal("50"),
            "y": Decimal("40"),
            "bounds": json.dumps({
                "min_lat": 25.7989,
                "max_lat": 25.8149,
                "min_lng": -80.1946,
                "max_lng": -80.1796
            })
        },
        {
            "city_id": "miami",
            "neighborhood_id": "downtown",
            "name": "Downtown",
            "x": Decimal("48"),
            "y": Decimal("50"),
            "bounds": json.dumps({
                "min_lat": 25.7717,
                "max_lat": 25.7867,
                "min_lng": -80.1997,
                "max_lng": -80.1847
            })
        }
    ]
    
    for neighborhood in neighborhoods:
        try:
            neighborhoods_table.put_item(Item=neighborhood)
            print(f"  ✓ Added neighborhood: {neighborhood['name']}")
        except Exception as e:
            print(f"  ✗ Error adding neighborhood {neighborhood['name']}: {e}")
    
    # Seed initial territory control
    control_table = dynamodb_resource.Table("TerritoryControl")
    import datetime
    current_week = datetime.datetime.now().strftime("%Y-W%U")
    
    controls = [
        {"neighborhood_id": "wynwood", "controlling_club": "club_1", "runs": Decimal("145"), "contested_by": ["club_2"]},
        {"neighborhood_id": "brickell", "controlling_club": "club_2", "runs": Decimal("98"), "contested_by": []},
        {"neighborhood_id": "south_beach", "controlling_club": "club_1", "runs": Decimal("203"), "contested_by": ["club_3"]},
        {"neighborhood_id": "coral_gables", "controlling_club": "club_3", "runs": Decimal("87"), "contested_by": ["club_1"]},
        {"neighborhood_id": "coconut_grove", "controlling_club": "club_2", "runs": Decimal("112"), "contested_by": []},
        {"neighborhood_id": "midtown", "controlling_club": "club_1", "runs": Decimal("167"), "contested_by": ["club_2", "club_3"]},
        {"neighborhood_id": "design_district", "controlling_club": None, "runs": Decimal("45"), "contested_by": ["club_1", "club_2"]},
        {"neighborhood_id": "little_havana", "controlling_club": "club_3", "runs": Decimal("76"), "contested_by": []},
        {"neighborhood_id": "edgewater", "controlling_club": "club_2", "runs": Decimal("134"), "contested_by": ["club_1"]},
        {"neighborhood_id": "downtown", "controlling_club": "club_1", "runs": Decimal("189"), "contested_by": ["club_2", "club_3"]}
    ]
    
    for control in controls:
        try:
            item = {
                "neighborhood_id": control["neighborhood_id"],
                "week": current_week,
                "controlling_club": control["controlling_club"],
                "total_runs": control["runs"],
                "contested_by": control["contested_by"],
                "last_updated": datetime.datetime.now().isoformat()
            }
            control_table.put_item(Item=item)
            print(f"  ✓ Set control for: {control['neighborhood_id']}")
        except Exception as e:
            print(f"  ✗ Error setting control for {control['neighborhood_id']}: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("Initializing Turf Runner Territory Control System")
    print("=" * 60)
    
    for table_def in TABLE_DEFS:
        create_table(table_def)
    
    print("\n" + "=" * 60)
    seed_miami_data()
    print("=" * 60)
    print("\n✓ Done! Territory system initialized.")
    print("\nNext steps:")
    print("1. Start the backend: sam local start-api")
    print("2. Start the frontend: npm run dev")
    print("3. Navigate to http://localhost:5173")
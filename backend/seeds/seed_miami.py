import boto3
import os

dynamodb = boto3.resource("dynamodb", endpoint_url="http://localhost:4566")
table = dynamodb.Table("CityLeaderboardSummary")

table.put_item(Item={
    "city_id": "miami",
    "leaderboard": [
        {"user_id": "u1", "user_name": "Alice", "total_distance": 12000, "total_runs": 5, "total_score": 3000},
        {"user_id": "u2", "user_name": "Bob", "total_distance": 10000, "total_runs": 4, "total_score": 2500},
        {"user_id": "u3", "user_name": "Charlie", "total_distance": 8000, "total_runs": 3, "total_score": 2000}
    ]
})
print("Seeded leaderboard for Miami")

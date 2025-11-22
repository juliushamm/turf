import os
import json
import boto3

# --- DynamoDB setup ---
DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT")
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
summary_table_name = os.environ.get("DDB_SUMMARY_TABLE", "CityLeaderboardSummary")
summary_table = dynamodb.Table(summary_table_name)

def lambda_handler(event, context):
    # --- Extract path parameter ---
    city_id = event.get("pathParameters", {}).get("city_id")
    if not city_id:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Missing city_id"})
        }

    # --- Fetch the precomputed leaderboard from summary table ---
    try:
        resp = summary_table.get_item(Key={"city_id": city_id})
        item = resp.get("Item")
        if not item:
            return {
                "statusCode": 200,
                "body": json.dumps({"city_id": city_id, "leaderboard": []})
            }

        leaderboard = item.get("leaderboard", [])[:20]  # Top 20

        return {
            "statusCode": 200,
            "body": json.dumps({"city_id": city_id, "leaderboard": leaderboard})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": f"Error querying summary table: {str(e)}"})
        }

import os
import json
import boto3
from decimal import Decimal
import datetime

DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT")
dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)

neighborhoods_table = dynamodb.Table("Neighborhoods")
control_table = dynamodb.Table("TerritoryControl")
clubs_table = dynamodb.Table("Clubs")

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

def cors_headers():
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type,Authorization",
        "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
    }

def get_current_week():
    return datetime.datetime.now().strftime("%Y-W%U")

def lambda_handler(event, context):
    """
    GET /territories/{city_id} - Get all territory data for a city
    GET /territories/{city_id}/neighborhood/{neighborhood_id} - Get specific neighborhood
    GET /territories/{city_id}/clubs - Get all clubs for a city
    """
    
    path = event.get("rawPath") or event.get("path", "/")
    method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod", "")
    path_params = event.get("pathParameters") or {}
    
    if method == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": cors_headers(),
            "body": ""
        }
    
    try:
        # GET /territories/{city_id}
        if method == "GET" and "/territories/" in path and "/neighborhood/" not in path and "/clubs" not in path:
            city_id = path_params.get("city_id")
            if not city_id:
                return {
                    "statusCode": 400,
                    "headers": cors_headers(),
                    "body": json.dumps({"error": "Missing city_id"})
                }
            
            # Get all neighborhoods for city
            neighborhoods_response = neighborhoods_table.query(
                KeyConditionExpression="city_id = :city_id",
                ExpressionAttributeValues={":city_id": city_id}
            )
            neighborhoods = neighborhoods_response.get("Items", [])
            
            # Get current week's control data
            current_week = get_current_week()
            territories = []
            
            for neighborhood in neighborhoods:
                neighborhood_id = neighborhood["neighborhood_id"]
                
                # Get control data
                try:
                    control_response = control_table.get_item(
                        Key={
                            "neighborhood_id": neighborhood_id,
                            "week": current_week
                        }
                    )
                    control_data = control_response.get("Item", {})
                except Exception as e:
                    print(f"Error fetching control for {neighborhood_id}: {e}")
                    control_data = {}
                
                territory = {
                    "id": neighborhood_id,
                    "name": neighborhood.get("name"),
                    "x": float(neighborhood.get("x", 0)),
                    "y": float(neighborhood.get("y", 0)),
                    "bounds": json.loads(neighborhood.get("bounds", "{}")),
                    "controlledBy": control_data.get("controlling_club"),
                    "contestedBy": control_data.get("contested_by", []),
                    "runs": float(control_data.get("total_runs", 0))
                }
                territories.append(territory)
            
            return {
                "statusCode": 200,
                "headers": cors_headers(),
                "body": json.dumps({
                    "city_id": city_id,
                    "territories": territories
                }, cls=DecimalEncoder)
            }
        
        # GET /territories/{city_id}/clubs
        elif method == "GET" and "/clubs" in path:
            city_id = path_params.get("city_id")
            if not city_id:
                return {
                    "statusCode": 400,
                    "headers": cors_headers(),
                    "body": json.dumps({"error": "Missing city_id"})
                }
            
            # Scan clubs for city (in production, use GSI)
            clubs_response = clubs_table.scan(
                FilterExpression="city_id = :city_id",
                ExpressionAttributeValues={":city_id": city_id}
            )
            clubs = clubs_response.get("Items", [])
            
            clubs_data = []
            for club in clubs:
                clubs_data.append({
                    "id": club["club_id"],
                    "name": club["name"],
                    "color": club["color"],
                    "memberCount": int(club.get("member_count", 0)),
                    "totalRuns": int(club.get("total_runs", 0)),
                    "territoriesControlled": int(club.get("territories_controlled", 0))
                })
            
            return {
                "statusCode": 200,
                "headers": cors_headers(),
                "body": json.dumps({
                    "city_id": city_id,
                    "clubs": clubs_data
                }, cls=DecimalEncoder)
            }
        
        # GET /territories/{city_id}/neighborhood/{neighborhood_id}
        elif method == "GET" and "/neighborhood/" in path:
            city_id = path_params.get("city_id")
            neighborhood_id = path_params.get("neighborhood_id")
            
            if not city_id or not neighborhood_id:
                return {
                    "statusCode": 400,
                    "headers": cors_headers(),
                    "body": json.dumps({"error": "Missing city_id or neighborhood_id"})
                }
            
            # Get neighborhood data
            neighborhood_response = neighborhoods_table.get_item(
                Key={
                    "city_id": city_id,
                    "neighborhood_id": neighborhood_id
                }
            )
            neighborhood = neighborhood_response.get("Item")
            
            if not neighborhood:
                return {
                    "statusCode": 404,
                    "headers": cors_headers(),
                    "body": json.dumps({"error": "Neighborhood not found"})
                }
            
            # Get control data
            current_week = get_current_week()
            control_response = control_table.get_item(
                Key={
                    "neighborhood_id": neighborhood_id,
                    "week": current_week
                }
            )
            control_data = control_response.get("Item", {})
            
            territory_detail = {
                "id": neighborhood_id,
                "name": neighborhood.get("name"),
                "x": float(neighborhood.get("x", 0)),
                "y": float(neighborhood.get("y", 0)),
                "bounds": json.loads(neighborhood.get("bounds", "{}")),
                "controlledBy": control_data.get("controlling_club"),
                "contestedBy": control_data.get("contested_by", []),
                "runs": float(control_data.get("total_runs", 0)),
                "lastUpdated": control_data.get("last_updated")
            }
            
            return {
                "statusCode": 200,
                "headers": cors_headers(),
                "body": json.dumps(territory_detail, cls=DecimalEncoder)
            }
        
        else:
            return {
                "statusCode": 404,
                "headers": cors_headers(),
                "body": json.dumps({"error": "Route not found"})
            }
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "statusCode": 500,
            "headers": cors_headers(),
            "body": json.dumps({"error": f"Internal server error: {str(e)}"})
        }
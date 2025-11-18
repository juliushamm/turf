import os
import json
import time
import requests
import boto3

STRAVA_CLIENT_ID = os.environ.get("STRAVA_CLIENT_ID")
STRAVA_CLIENT_SECRET = os.environ.get("STRAVA_CLIENT_SECRET")
STRAVA_REDIRECT_URI = os.environ.get("STRAVA_REDIRECT_URI", "http://localhost:3000/callback")
DDB_USERS_TABLE = os.environ.get("DDB_USERS_TABLE", "TurfUsers")
DYNAMO_ENDPOINT = os.environ.get("DYNAMO_ENDPOINT")

dynamodb = boto3.resource("dynamodb", endpoint_url=DYNAMO_ENDPOINT)
users_table = dynamodb.Table(DDB_USERS_TABLE)

def response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }

def exchange_token(code):
    url = "https://www.strava.com/oauth/token"
    payload = {
        "client_id": STRAVA_CLIENT_ID,
        "client_secret": STRAVA_CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code"
    }
    return requests.post(url, data=payload).json()

def lambda_handler(event, context):
    path = event.get("rawPath") or event.get("path") or "/"
    http_method = event.get("httpMethod", "GET")

    # /auth
    if path == "/auth":
        auth_url = (
            f"https://www.strava.com/oauth/authorize"
            f"?client_id={STRAVA_CLIENT_ID}"
            f"&response_type=code"
            f"&redirect_uri={STRAVA_REDIRECT_URI}"
            f"&scope=activity:read_all"
            f"&approval_prompt=auto"
        )
        return response(200, {"auth_url": auth_url})

    # /callback (accept GET from Strava and POST for testing)
    if path == "/callback":
        code = None
        if http_method == "GET":
            code = (event.get("queryStringParameters") or {}).get("code")
        if http_method == "POST" and not code:
            try:
                body = json.loads(event.get("body", "{}"))
                code = body.get("code")
            except Exception:
                code = None

        if not code:
            return response(400, {"error": "Missing authorization code"})

        token_data = exchange_token(code)
        if "access_token" not in token_data:
            return response(500, {"error": "Token exchange failed", "details": token_data})

        athlete = token_data.get("athlete")
        if athlete:
            users_table.put_item(
                Item={
                    "user_id": str(athlete["id"]),
                    "access_token": token_data.get("access_token"),
                    "refresh_token": token_data.get("refresh_token"),
                    "expires_at": int(token_data.get("expires_at", time.time())),
                    "name": f"{athlete.get('firstname','')} {athlete.get('lastname','')}".strip()
                }
            )

        return response(200, {"message": "Tokens saved", "athlete_id": athlete.get("id")})

    return response(404, {"error": "Route not found"})

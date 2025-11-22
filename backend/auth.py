# backend/auth.py
import os
import json
import time
import requests
import boto3
from dataclasses import dataclass, asdict
from typing import Dict, Any
from urllib.parse import quote

@dataclass
class StravaConfig:
    client_id: str
    client_secret: str
    redirect_uri: str

    @classmethod
    def from_env(cls):
        client_id = os.environ.get("STRAVA_CLIENT_ID")
        client_secret = os.environ.get("STRAVA_CLIENT_SECRET")
        redirect_uri = os.environ.get("STRAVA_REDIRECT_URI", "http://localhost:3000/auth/callback")
        if not client_id or not client_secret:
            raise ValueError("STRAVA_CLIENT_ID or STRAVA_CLIENT_SECRET not set")
        return cls(client_id, client_secret, redirect_uri)

@dataclass
class UserTokens:
    user_id: str
    access_token: str
    refresh_token: str
    expires_at: int
    name: str

    def to_dynamo_item(self):
        now = int(time.time())
        return {**asdict(self), "created_at": now, "updated_at": now}

class StravaOAuthService:
    def __init__(self, config: StravaConfig):
        self.config = config
        self.token_url = "https://www.strava.com/oauth/token"
        self.auth_url = "https://www.strava.com/oauth/authorize"

    def get_authorization_url(self) -> str:
        return (
            f"{self.auth_url}?client_id={self.config.client_id}"
            f"&response_type=code&redirect_uri={quote(self.config.redirect_uri)}"
            f"&scope=activity:read_all&approval_prompt=auto"
        )

    def exchange_token(self, code: str) -> Dict[str, Any]:
        payload = {
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "code": code,
            "grant_type": "authorization_code"
        }
        resp = requests.post(self.token_url, data=payload, timeout=10)
        resp.raise_for_status()
        return resp.json()

class UserRepository:
    def __init__(self):
        table_name = os.environ.get("DDB_USERS_TABLE", "TurfUsers")
        endpoint_url = os.environ.get("DYNAMO_ENDPOINT")
        self.dynamodb = boto3.resource("dynamodb", endpoint_url=endpoint_url)
        self.table = self.dynamodb.Table(table_name)

    def save_user_tokens(self, tokens: UserTokens):
        self.table.put_item(Item=tokens.to_dynamo_item())

def cors_headers():
    """Return CORS headers for API Gateway"""
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type,Authorization",
        "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
    }

def lambda_handler(event, context):
    print(f"Event: {json.dumps(event)}")  # Debug logging
    
    path = event.get("rawPath") or event.get("path", "/")
    method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod", "")
    
    # Handle OPTIONS preflight requests
    if method == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": cors_headers(),
            "body": ""
        }
    
    # ---- Step 1: Redirect to Strava login ----
    if path.endswith("/auth"):
        try:
            config = StravaConfig.from_env()
            oauth = StravaOAuthService(config)
            auth_url = oauth.get_authorization_url()
            
            print(f"Redirecting to Strava auth URL: {auth_url}")
            
            return {
                "statusCode": 302,
                "headers": {
                    **cors_headers(),
                    "Location": auth_url
                },
                "body": ""
            }
        except Exception as e:
            print(f"Auth initialization error: {str(e)}")
            return {
                "statusCode": 500,
                "headers": cors_headers(),
                "body": json.dumps({"error": f"Auth initialization failed: {str(e)}"})
            }

    # ---- Step 2: Handle Strava callback ----
    if path.endswith("/callback") or "/auth/callback" in path:
        params = event.get("queryStringParameters") or {}
        code = params.get("code")
        error = params.get("error")
        
        print(f"Callback params: {params}")
        
        # Handle Strava error response
        if error:
            frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:5173")
            error_redirect = f"{frontend_url}/?error={quote(error)}"
            print(f"Strava error, redirecting to: {error_redirect}")
            return {
                "statusCode": 302,
                "headers": {
                    **cors_headers(),
                    "Location": error_redirect
                },
                "body": ""
            }
        
        if not code:
            print("No code in callback")
            return {
                "statusCode": 400,
                "headers": cors_headers(),
                "body": json.dumps({"error": "Missing authorization code"})
            }

        config = StravaConfig.from_env()
        oauth = StravaOAuthService(config)
        repo = UserRepository()

        try:
            print(f"Exchanging code for token...")
            token_data = oauth.exchange_token(code)
            athlete = token_data.get("athlete", {})
            
            user_tokens = UserTokens(
                user_id=str(athlete.get("id")),
                access_token=token_data["access_token"],
                refresh_token=token_data["refresh_token"],
                expires_at=int(token_data["expires_at"]),
                name=f"{athlete.get('firstname', '')} {athlete.get('lastname', '')}".strip()
            )
            
            print(f"Saving tokens for user {user_tokens.user_id}")
            repo.save_user_tokens(user_tokens)

            # Redirect to frontend with success
            frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:5173")
            redirect_url = (
                f"{frontend_url}/callback?"
                f"success=true&user_id={user_tokens.user_id}"
                f"&name={quote(user_tokens.name)}"
            )
            
            print(f"Redirecting to frontend: {redirect_url}")
            
            return {
                "statusCode": 302,
                "headers": {
                    **cors_headers(),
                    "Location": redirect_url
                },
                "body": ""
            }

        except requests.exceptions.HTTPError as e:
            error_msg = f"Strava API error: {e.response.text if hasattr(e, 'response') else str(e)}"
            print(f"HTTP Error: {error_msg}")
            return {
                "statusCode": 500,
                "headers": cors_headers(),
                "body": json.dumps({"error": error_msg})
            }
        except Exception as e:
            print(f"Token exchange error: {str(e)}")
            return {
                "statusCode": 500,
                "headers": cors_headers(),
                "body": json.dumps({"error": f"Token exchange failed: {str(e)}"})
            }

    return {
        "statusCode": 404,
        "headers": cors_headers(),
        "body": json.dumps({"error": "Route not found", "path": path})
    }
import os
import json
import time
from typing import Dict, Any, Optional
import requests
import boto3
from dataclasses import dataclass, asdict

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class StravaConfig:
    """Configuration for Strava OAuth"""
    client_id: str
    client_secret: str
    redirect_uri: str
    
    @classmethod
    def from_env(cls) -> 'StravaConfig':
        """Load config from environment with validation"""
        client_id = os.environ.get("STRAVA_CLIENT_ID")
        client_secret = os.environ.get("STRAVA_CLIENT_SECRET")
        redirect_uri = os.environ.get("STRAVA_REDIRECT_URI", "http://localhost:3000/callback")
        
        if not client_id:
            raise ValueError("STRAVA_CLIENT_ID not set")
        if not client_secret:
            raise ValueError("STRAVA_CLIENT_SECRET not set")
            
        return cls(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri
        )


@dataclass
class DynamoConfig:
    """Configuration for DynamoDB"""
    users_table: str
    activities_table: str
    leaderboard_table: str
    endpoint_url: Optional[str] = None
    
    @classmethod
    def from_env(cls) -> 'DynamoConfig':
        """Load DynamoDB config from environment"""
        return cls(
            users_table=os.environ.get("DDB_USERS_TABLE", "TurfUsers"),
            activities_table=os.environ.get("DDB_ACTIVITIES_TABLE", "TurfActivities"),
            leaderboard_table=os.environ.get("DDB_LEADERBOARD_TABLE", "city_leaderboard"),
            endpoint_url=os.environ.get("DYNAMO_ENDPOINT")
        )


@dataclass
class UserTokens:
    """User authentication tokens and metadata"""
    user_id: str
    access_token: str
    refresh_token: str
    expires_at: int
    name: str
    created_at: Optional[int] = None
    updated_at: Optional[int] = None
    
    def to_dynamo_item(self) -> Dict[str, Any]:
        """Convert to DynamoDB item format"""
        item = asdict(self)
        # Add timestamps
        now = int(time.time())
        item['updated_at'] = now
        if not item.get('created_at'):
            item['created_at'] = now
        return item
    
    def is_expired(self) -> bool:
        """Check if access token is expired"""
        return time.time() >= self.expires_at
    
    @classmethod
    def from_strava_response(cls, token_data: Dict[str, Any]) -> 'UserTokens':
        """Create UserTokens from Strava OAuth response"""
        athlete = token_data.get("athlete", {})
        athlete_id = str(athlete.get("id", "unknown"))
        
        first = athlete.get('firstname', '')
        last = athlete.get('lastname', '')
        name = f"{first} {last}".strip() or "Unknown"
        
        return cls(
            user_id=athlete_id,
            access_token=token_data["access_token"],
            refresh_token=token_data["refresh_token"],
            expires_at=int(token_data.get("expires_at", time.time() + 21600)),
            name=name
        )


@dataclass
class Activity:
    """Strava activity data"""
    activity_id: str
    user_id: str
    name: str
    distance: float  # meters
    moving_time: int  # seconds
    elapsed_time: int  # seconds
    total_elevation_gain: float  # meters
    sport_type: str
    start_date: str
    start_latlng: Optional[list] = None
    end_latlng: Optional[list] = None
    city: Optional[str] = None
    created_at: Optional[int] = None
    
    def to_dynamo_item(self) -> Dict[str, Any]:
        """Convert to DynamoDB item format"""
        item = asdict(self)
        if not item.get('created_at'):
            item['created_at'] = int(time.time())
        return item


@dataclass
class LeaderboardEntry:
    """City leaderboard entry"""
    city: str
    user_id: str
    name: str
    total_distance: float
    activity_count: int
    last_activity_date: str
    updated_at: Optional[int] = None
    
    def to_dynamo_item(self) -> Dict[str, Any]:
        """Convert to DynamoDB item format"""
        item = asdict(self)
        item['updated_at'] = int(time.time())
        return item


# ============================================================================
# SERVICE LAYER
# ============================================================================

class StravaOAuthService:
    """Handles Strava OAuth flows"""
    
    def __init__(self, config: StravaConfig):
        self.config = config
        self.token_url = "https://www.strava.com/oauth/token"
        self.auth_url = "https://www.strava.com/oauth/authorize"
    
    def get_authorization_url(self) -> str:
        """Generate Strava authorization URL"""
        return (
            f"{self.auth_url}"
            f"?client_id={self.config.client_id}"
            f"&response_type=code"
            f"&redirect_uri={self.config.redirect_uri}"
            f"&scope=activity:read_all"
            f"&approval_prompt=auto"
        )
    
    def exchange_token(self, code: str) -> Dict[str, Any]:
        """Exchange authorization code for access token"""
        payload = {
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "code": code,
            "grant_type": "authorization_code"
        }
        
        resp = requests.post(self.token_url, data=payload, timeout=10)
        
        if resp.status_code != 200:
            return {
                "error": "Strava token exchange failed",
                "status": resp.status_code,
                "response": resp.text
            }
        
        return resp.json()
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh an expired access token"""
        payload = {
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token"
        }
        
        resp = requests.post(self.token_url, data=payload, timeout=10)
        
        if resp.status_code != 200:
            return {
                "error": "Token refresh failed",
                "status": resp.status_code,
                "response": resp.text
            }
        
        return resp.json()


class UserRepository:
    """Handles user data persistence in DynamoDB"""
    
    def __init__(self, config: DynamoConfig):
        self.dynamodb = boto3.resource("dynamodb", endpoint_url=config.endpoint_url)
        self.users_table = self.dynamodb.Table(config.users_table)
    
    def save_user_tokens(self, tokens: UserTokens) -> None:
        """Save user tokens to DynamoDB"""
        self.users_table.put_item(Item=tokens.to_dynamo_item())
    
    def get_user_tokens(self, user_id: str) -> Optional[UserTokens]:
        """Retrieve user tokens from DynamoDB"""
        response = self.users_table.get_item(Key={"user_id": user_id})
        
        if "Item" not in response:
            return None
        
        item = response["Item"]
        return UserTokens(**item)
    
    def update_user_tokens(self, user_id: str, access_token: str, refresh_token: str, expires_at: int) -> None:
        """Update user tokens after refresh"""
        self.users_table.update_item(
            Key={"user_id": user_id},
            UpdateExpression="SET access_token = :at, refresh_token = :rt, expires_at = :ea, updated_at = :ua",
            ExpressionAttributeValues={
                ":at": access_token,
                ":rt": refresh_token,
                ":ea": expires_at,
                ":ua": int(time.time())
            }
        )


class ActivityRepository:
    """Handles activity data persistence"""
    
    def __init__(self, config: DynamoConfig):
        self.dynamodb = boto3.resource("dynamodb", endpoint_url=config.endpoint_url)
        self.activities_table = self.dynamodb.Table(config.activities_table)
    
    def save_activity(self, activity: Activity) -> None:
        """Save activity to DynamoDB"""
        self.activities_table.put_item(Item=activity.to_dynamo_item())
    
    def get_user_activities(self, user_id: str) -> list:
        """Get all activities for a user"""
        response = self.activities_table.query(
            KeyConditionExpression="user_id = :uid",
            ExpressionAttributeValues={":uid": user_id}
        )
        return response.get("Items", [])


class LeaderboardRepository:
    """Handles leaderboard data persistence"""
    
    def __init__(self, config: DynamoConfig):
        self.dynamodb = boto3.resource("dynamodb", endpoint_url=config.endpoint_url)
        self.leaderboard_table = self.dynamodb.Table(config.leaderboard_table)
    
    def save_entry(self, entry: LeaderboardEntry) -> None:
        """Save leaderboard entry to DynamoDB"""
        self.leaderboard_table.put_item(Item=entry.to_dynamo_item())
    
    def get_city_leaderboard(self, city: str, limit: int = 10) -> list:
        """Get top users for a city"""
        response = self.leaderboard_table.query(
            KeyConditionExpression="city = :c",
            ExpressionAttributeValues={":c": city},
            ScanIndexForward=False,  # Descending order
            Limit=limit
        )
        return response.get("Items", [])


# ============================================================================
# LAMBDA HANDLER
# ============================================================================

def create_response(status: int, body: Dict[str, Any]) -> Dict[str, Any]:
    """Create Lambda response"""
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body)
    }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Main Lambda handler for Strava OAuth"""
    
    try:
        # Initialize services with validated config
        strava_config = StravaConfig.from_env()
        dynamo_config = DynamoConfig.from_env()
        
        oauth_service = StravaOAuthService(strava_config)
        user_repo = UserRepository(dynamo_config)
        
    except ValueError as e:
        return create_response(500, {"error": f"Configuration error: {str(e)}"})
    except Exception as e:
        return create_response(500, {"error": f"Initialization error: {str(e)}"})
    
    # Route handling
    path = event.get("rawPath") or event.get("path", "/")
    http_method = event.get("httpMethod", "GET")
    
    # /auth endpoint - return authorization URL
    if path.endswith("/auth"):
        auth_url = oauth_service.get_authorization_url()
        return create_response(200, {"auth_url": auth_url})
    
    # /callback endpoint - handle OAuth callback
    if path.endswith("/callback"):
        # Extract authorization code
        code = None
        
        if http_method == "GET":
            params = event.get("queryStringParameters") or {}
            code = params.get("code")
        elif http_method == "POST":
            try:
                body = json.loads(event.get("body", "{}"))
                code = body.get("code")
            except json.JSONDecodeError:
                return create_response(400, {"error": "Invalid JSON in request body"})
        
        if not code:
            return create_response(400, {"error": "Missing authorization code"})
        
        # Exchange code for tokens
        token_data = oauth_service.exchange_token(code)
        
        if "error" in token_data:
            return create_response(500, token_data)
        
        if "access_token" not in token_data:
            return create_response(500, {
                "error": "Invalid token response",
                "details": token_data
            })
        
        # Create and save user tokens
        try:
            user_tokens = UserTokens.from_strava_response(token_data)
            user_repo.save_user_tokens(user_tokens)
            
            return create_response(200, {
                "message": "Authentication successful",
                "athlete_id": user_tokens.user_id,
                "name": user_tokens.name
            })
            
        except Exception as e:
            return create_response(500, {
                "error": "Failed to save user data",
                "details": str(e)
            })
    
    # Unknown route
    return create_response(404, {"error": "Route not found"})
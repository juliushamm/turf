# Turf - Strava Integration API

Turf is a serverless project that integrates with Strava to track athlete activities, save tokens, and maintain leaderboards for cities and clubs. The project is designed to run locally using AWS SAM and LocalStack, or deployed to AWS in production.

---

## Table of Contents

1. [Project Overview](#project-overview)  
2. [Folder Structure](#folder-structure)  
3. [Environment Variables](#environment-variables)  
4. [Setup & Local Development](#setup--local-development)  
5. [API Endpoints](#api-endpoints)  
6. [Lambda Functions](#lambda-functions)  
7. [Deploying to GitHub](#deploying-to-github)  

---

## Project Overview

The Turf project provides:

- **Strava OAuth integration:** Authenticate athletes and exchange authorization codes for access tokens.  
- **DynamoDB storage:** Save user tokens, activities, and leaderboard data.  
- **Leaderboard updates:** Pull latest activities from Strava and update city leaderboards.  
- **Serverless architecture:** Built with AWS Lambda functions and API Gateway (LocalStack-compatible).  

---

## Folder Structure

```

turf/
├─ backend/
│  ├─ handler.py             # Handles /auth and /callback routes
│  ├─ db_init.py             # Initializes DynamoDB tables
│  ├─ leaderboard.py         # Fetch city leaderboard
│  ├─ update_leaderboard.py  # Pulls activities from Strava and updates tables
├─ env.example.json          # Template for environment variables (do not commit secrets)
├─ template.yaml             # SAM template defining functions, tables, and API Gateway
├─ README.md                 # This file

````

---

## Environment Variables

Create a copy of `env.example.json` as `env.json` and fill in your own values. This file is ignored in Git.

Example `env.example.json`:

```json
{
  "TurfLambda": {
    "STRAVA_CLIENT_ID": "YOUR_STRAVA_CLIENT_ID",
    "STRAVA_CLIENT_SECRET": "YOUR_STRAVA_CLIENT_SECRET",
    "STRAVA_REDIRECT_URI": "http://localhost:3000/callback",
    "DYNAMO_ENDPOINT": "http://host.docker.internal:4566",
    "DDB_USERS_TABLE": "TurfUsers",
    "DDB_ACTIVITIES_TABLE": "TurfActivities",
    "DDB_LEADERBOARD_TABLE": "city_leaderboard"
  },
  "DbInitLambda": {
    "DYNAMO_ENDPOINT": "http://host.docker.internal:4566"
  },
  "UpdateLeaderboardLambda": {
    "STRAVA_CLIENT_ID": "YOUR_STRAVA_CLIENT_ID",
    "STRAVA_CLIENT_SECRET": "YOUR_STRAVA_CLIENT_SECRET",
    "DDB_USERS_TABLE": "TurfUsers",
    "DDB_ACTIVITIES_TABLE": "TurfActivities",
    "DDB_LEADERBOARD_TABLE": "city_leaderboard",
    "DYNAMO_ENDPOINT": "http://host.docker.internal:4566"
  },
  "LeaderboardLambda": {
    "DDB_CITY_TABLE": "city_leaderboard",
    "DYNAMO_ENDPOINT": "http://host.docker.internal:4566"
  }
}
````

---

## Setup & Local Development

1. **Install dependencies**
   Ensure you have Python, AWS CLI, LocalStack, and SAM CLI installed.

2. **Start LocalStack**

   ```bash
   localstack start
   ```

3. **Initialize DynamoDB tables**

   ```bash
   sam local invoke DbInitLambda --env-vars env.json
   ```

4. **Start the API locally**

   ```bash
   sam local start-api --env-vars env.json
   ```

5. **Authorize Strava**
   Visit the `/auth` endpoint:

   ```bash
   curl http://127.0.0.1:3000/auth
   ```

   Use the URL in a browser to authorize your app. Strava will redirect to `/callback` with a code.

6. **Exchange code for tokens**

   ```bash
   curl -X POST http://127.0.0.1:3000/callback -H "Content-Type: application/json" -d '{"code":"YOUR_CODE_HERE"}'
   ```

7. **Update the leaderboard**

   ```bash
   sam local invoke UpdateLeaderboardLambda --env-vars env.json
   ```

8. **Fetch leaderboard data**

   ```bash
   curl http://127.0.0.1:3000/leaderboard/{city_id}
   ```

---

## API Endpoints

| Route                    | Method   | Description                                                          |
| ------------------------ | -------- | -------------------------------------------------------------------- |
| `/auth`                  | GET      | Returns a Strava OAuth URL for authorization                         |
| `/callback`              | GET/POST | Exchanges authorization code for access tokens and saves to DynamoDB |
| `/leaderboard/{city_id}` | GET      | Fetches leaderboard for a specific city                              |

---

## Lambda Functions

| Lambda Function           | Purpose                                                       |
| ------------------------- | ------------------------------------------------------------- |
| `TurfLambda`              | Handles `/auth` and `/callback` routes, Strava OAuth          |
| `DbInitLambda`            | Creates required DynamoDB tables locally                      |
| `LeaderboardLambda`       | Returns leaderboard data for a city                           |
| `UpdateLeaderboardLambda` | Fetches latest Strava activities for users and updates tables |


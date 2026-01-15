import os
import json
import requests
from datetime import datetime, timedelta

TOKEN_FILE = "zoho_tokens.json"
CLIENT_ID = os.environ.get("ZOHO_CLIENT_ID")
CLIENT_SECRET = os.environ.get("ZOHO_CLIENT_SECRET")
REFRESH_TOKEN_URL = "https://accounts.zoho.com/oauth/v2/token"

def load_tokens():
    """Load tokens from JSON file."""
    try:
        if not os.path.exists(TOKEN_FILE):
            raise Exception("Tokens file not found.")
        with open(TOKEN_FILE, "r", encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:
        raise Exception(f"Error loading tokens: {str(e)}")

def save_tokens(tokens):
    """Save tokens to JSON file."""
    try:
        with open(TOKEN_FILE, "w", encoding='utf-8') as file:
            json.dump(tokens, file, indent=4)
    except Exception as e:
        raise Exception(f"Error saving tokens: {str(e)}")

def refresh_access_token():
    """Refresh access token using refresh token from the token file."""
    tokens = load_tokens()
    refresh_token = tokens.get("refresh_token")

    if not refresh_token:
        raise Exception("Missing refresh token. Please reauthorize.")

    params = {
        "refresh_token": refresh_token,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "refresh_token"
    }

    response = requests.post(REFRESH_TOKEN_URL, params=params)

    if response.status_code == 200:
        new_tokens = response.json()
        tokens["access_token"] = new_tokens["access_token"]
        tokens["expires_at"] = (datetime.now() + timedelta(seconds=new_tokens.get("expires_in", 3600))).timestamp()
        # Update refresh token if provided
        if "refresh_token" in new_tokens:
            tokens["refresh_token"] = new_tokens["refresh_token"]
        save_tokens(tokens)
        return tokens["access_token"]
    else:
        raise Exception(f"Failed to refresh access token: {response.json()}")

def get_valid_access_token():
    """Get a valid access token, refreshing if necessary."""
    try:
        tokens = load_tokens()
        access_token = tokens.get("access_token")
        expires_at = tokens.get("expires_at", 0)

        # Check if token is expired (with 5-minute buffer)
        if not access_token or datetime.now().timestamp() >= expires_at - 300:
            print("Access token expired or missing, refreshing...")
            return refresh_access_token()

        return access_token
    except Exception as e:
        raise Exception(f"Error getting access token: {str(e)}")
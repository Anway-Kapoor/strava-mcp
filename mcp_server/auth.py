import os 
import requests
import json
import time
import threading
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class StravaAuth:
    
    
    def __init__(self):
        self._lock = threading.Lock()
        self._access_token = None
        self._refresh_token = None
        self._expires_at = None
        
        self.client_id = os.getenv("STRAVA_CLIENT_ID")
        self.client_secret = os.getenv("STRAVA_CLIENT_SECRET")
        
        self._load_tokens_from_env()
        
    def _load_tokens_from_env(self):
        
        self._access_token = os.getenv("STRAVA_ACCESS_TOKEN")
        self._refresh_token = os.getenv("STRAVA_REFRESH_TOKEN")
        
        expires_at_str = os.getenv("STRAVA_TOKEN_EXPIRES_AT")
        if expires_at_str:
            try:
                self._expires_at = int(expires_at_str)
            except ValueError:
                self._expires_at = None
    
    def _is_token_expired(self) -> bool:
        
        if not self._expires_at:
            return True
        
        buffer_seconds = 300
        return time.time() >= (self._expires_at - buffer_seconds)
    
    def _refresh_access_token(self) -> bool:
        
        if not self.client_id or not self.client_secret or not self._refresh_token:
            print("[ERROR] Missing credentials for token refresh", flush=True)
            return False
        
        print("[REFRESH] Refreshing Strava access token...", flush=True)
        
        token_url = "https://www.strava.com/oauth/token"
        payload = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": self._refresh_token
        }
        
        try:
            response = requests.post(token_url, data=payload, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            
            self._access_token = token_data["access_token"]
            self._refresh_token = token_data["refresh_token"]
            self._expires_at = token_data.get("expires_at")
            
            self._save_tokens_to_env()
            
            print("[OK] Token refreshed successfully", flush=True)
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to refresh token: {e}", flush=True)
            return False
        except json.JSONDecodeError as e:
            print(f"[ERROR] Invalid response when refreshing token: {e}", flush=True)
            return False
        except KeyError as e:
            print(f"[ERROR] Missing required field in token response: {e}", flush=True)
            return False
    
    def _save_tokens_to_env(self):
        
        env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
        
        try:
            existing_vars = {}
            if os.path.exists(env_path):
                with open(env_path, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and '=' in line and not line.startswith('#'):
                            key, value = line.split('=', 1)
                            existing_vars[key.strip()] = value.strip()
            
            if self._access_token:
                existing_vars['STRAVA_ACCESS_TOKEN'] = self._access_token
            if self._refresh_token:
                existing_vars['STRAVA_REFRESH_TOKEN'] = self._refresh_token
            if self._expires_at:
                existing_vars['STRAVA_TOKEN_EXPIRES_AT'] = str(self._expires_at)
            
            with open(env_path, 'w') as f:
                for key, value in existing_vars.items():
                    f.write(f"{key}={value}\n")
                    
            print(f"[SAVE] Updated tokens saved to {env_path}", flush=True)
            
        except Exception as e:
            print(f"[WARNING]  Warning: Could not save tokens to .env file: {e}", flush=True)
    
    def _test_token_validity(self, token: str) -> bool:
        
        try:
            test_url = "https://www.strava.com/api/v3/athlete"
            response = requests.get(
                test_url, 
                headers={"Authorization": f"Bearer {token}"}, 
                timeout=10
            )
            return response.status_code == 200
            
        except requests.exceptions.RequestException:
            return False
    
    def get_valid_token(self) -> Optional[str]:
        
        with self._lock:
            if not self._access_token:
                print("[ERROR] No access token available. Please run OAuth setup.", flush=True)
                return None
            
            return self._access_token

    def manual_refresh_token(self) -> bool:
        
        return self._refresh_access_token()

_auth_instance = StravaAuth()

def get_access_token() -> Optional[str]:
    
    return _auth_instance.get_valid_token()

def is_authenticated() -> bool:
    
    token = get_access_token()
    return token is not None

def get_athlete_info() -> Optional[dict]:
    
    token = get_access_token()
    if not token:
        return None
    
    try:
        response = requests.get(
            "https://www.strava.com/api/v3/athlete",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to get athlete info: {e}", flush=True)
        return None

def reset_authentication():
    
    global _auth_instance
    _auth_instance = StravaAuth()
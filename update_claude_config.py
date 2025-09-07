"""
Claude Desktop Config Token Updater
Automatically updates Strava tokens in Claude Desktop configuration file

NOTE: For new setups, consider using setup_complete.py instead.
This script is primarily for token refresh scenarios.
"""

import json
import os
import sys
import time
import requests
from typing import Optional, Dict, Any
from pathlib import Path

class ClaudeConfigUpdater:
    """Updates Claude Desktop config with fresh Strava tokens"""
    
    def __init__(self):
        # Claude Desktop config file location
        self.config_path = Path(os.path.expanduser("~")) / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
        
        # Fallback config locations for different systems
        self.config_paths = [
            self.config_path,  # Windows
            Path(os.path.expanduser("~")) / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",  # macOS
            Path(os.path.expanduser("~")) / ".config" / "claude-desktop" / "config.json",  # Linux
        ]
        
        self.client_id = None
        self.client_secret = None
        self.refresh_token = None
        
    def find_config_file(self) -> Optional[Path]:
        """Find the Claude Desktop config file"""
        for config_path in self.config_paths:
            if config_path.exists():
                return config_path
        return None
    
    def load_config(self) -> Optional[Dict[Any, Any]]:
        """Load the current Claude Desktop configuration"""
        config_path = self.find_config_file()
        if not config_path:
            print("[ERROR] Could not find Claude Desktop config file")
            return None
            
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                print(f"[OK] Loaded config from {config_path}")
                return config
        except Exception as e:
            print(f"[ERROR] Error loading config: {e}")
            return None
    
    def save_config(self, config: Dict[Any, Any]) -> bool:
        """Save the updated configuration"""
        config_path = self.find_config_file()
        if not config_path:
            return False
            
        try:
            # Create backup
            backup_path = config_path.with_suffix('.json.backup')
            if config_path.exists():
                import shutil
                shutil.copy2(config_path, backup_path)
                print(f" Created backup at {backup_path}")
            
            # Save updated config
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"[OK] Updated config saved to {config_path}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error saving config: {e}")
            return False
    
    def load_env_credentials(self) -> bool:
        """Load credentials from .env file"""
        env_path = Path(__file__).parent / '.env'
        
        if not env_path.exists():
            print(f"[ERROR] .env file not found at {env_path}")
            return False
        
        try:
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        if key.strip() == 'STRAVA_CLIENT_ID':
                            self.client_id = value.strip()
                        elif key.strip() == 'STRAVA_CLIENT_SECRET':
                            self.client_secret = value.strip()
                        elif key.strip() == 'STRAVA_REFRESH_TOKEN':
                            self.refresh_token = value.strip()
            
            if not all([self.client_id, self.client_secret, self.refresh_token]):
                print("[ERROR] Missing required credentials in .env file")
                return False
                
            print("[OK] Loaded credentials from .env file")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error reading .env file: {e}")
            return False

    def extract_tokens_from_config(self, config: Dict[Any, Any]) -> bool:
        """Extract current tokens from the config"""
        try:
            strava_config = config.get('mcpServers', {}).get('strava-mcp', {})
            env_vars = strava_config.get('env', {})
            
            self.client_id = env_vars.get('STRAVA_CLIENT_ID')
            self.client_secret = env_vars.get('STRAVA_CLIENT_SECRET')
            self.refresh_token = env_vars.get('STRAVA_REFRESH_TOKEN')
            
            if not all([self.client_id, self.client_secret, self.refresh_token]):
                print("[ERROR] Missing required tokens in config")
                return False
                
            print("[OK] Extracted tokens from config")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error extracting tokens: {e}")
            return False
    
    def refresh_strava_tokens(self) -> Optional[Dict[str, Any]]:
        """Get fresh tokens from Strava"""
        if not all([self.client_id, self.client_secret, self.refresh_token]):
            print("[ERROR] Missing credentials for token refresh")
            return None
            
        print("[REFRESH] Refreshing Strava tokens...")
        
        token_url = "https://www.strava.com/oauth/token"
        payload = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token
        }
        
        try:
            response = requests.post(token_url, data=payload, timeout=30)
            response.raise_for_status()
            
            tokens = response.json()
            
            print("[OK] Successfully refreshed tokens!")
            print(f"   New Access Token: {tokens['access_token'][:10]}...")
            print(f"   New Refresh Token: {tokens['refresh_token'][:10]}...")
            print(f"   Expires At: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(tokens['expires_at']))}")
            
            return tokens
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to refresh tokens: {e}")
            return None
    
    def update_config_with_tokens(self, config: Dict[Any, Any], tokens: Dict[str, Any]) -> bool:
        """Update the config with new tokens"""
        try:
            # Ensure the structure exists
            if 'mcpServers' not in config:
                config['mcpServers'] = {}
            
            if 'strava-mcp' not in config['mcpServers']:
                print("[ERROR] No strava-mcp server found in config")
                return False
            
            if 'env' not in config['mcpServers']['strava-mcp']:
                config['mcpServers']['strava-mcp']['env'] = {}
            
            # Update tokens
            env_vars = config['mcpServers']['strava-mcp']['env']
            env_vars['STRAVA_ACCESS_TOKEN'] = tokens['access_token']
            env_vars['STRAVA_REFRESH_TOKEN'] = tokens['refresh_token']
            env_vars['STRAVA_TOKEN_EXPIRES_AT'] = str(tokens['expires_at'])
            
            # Always update client credentials from .env file
            env_vars['STRAVA_CLIENT_ID'] = self.client_id
            env_vars['STRAVA_CLIENT_SECRET'] = self.client_secret
            
            print("[OK] Updated config with new tokens")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error updating config: {e}")
            return False
    
    def test_updated_tokens(self, access_token: str) -> bool:
        """Test the new tokens with a simple API call"""
        print("[TEST] Testing updated tokens...")
        
        try:
            headers = {'Authorization': f'Bearer {access_token}'}
            response = requests.get('https://www.strava.com/api/v3/athlete', headers=headers, timeout=10)
            response.raise_for_status()
            
            athlete = response.json()
            print(f"[OK] Token test successful!")
            print(f"   Authenticated as: {athlete.get('firstname', '')} {athlete.get('lastname', '')}")
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Token test failed: {e}")
            return False
    
    def update_tokens(self) -> bool:
        """Main method to update tokens in Claude Desktop config"""
        print("[START] Claude Desktop Config Token Updater")
        print("=" * 50)
        
        # Step 1: Load current config
        config = self.load_config()
        if not config:
            return False
        
        # Step 2: Load credentials from .env file
        if not self.load_env_credentials():
            return False
        
        # Step 3: Refresh tokens from Strava
        new_tokens = self.refresh_strava_tokens()
        if not new_tokens:
            return False
        
        # Step 4: Update config with new tokens
        if not self.update_config_with_tokens(config, new_tokens):
            return False
        
        # Step 5: Test new tokens
        if not self.test_updated_tokens(new_tokens['access_token']):
            print("[WARNING]  Warning: Token test failed, but continuing...")
        
        # Step 6: Save updated config
        if not self.save_config(config):
            return False
        
        print("\n Claude Desktop config updated successfully!")
        print("=" * 50)
        print("Your Claude Desktop will now use the fresh tokens.")
        print("You may need to restart Claude Desktop for changes to take effect.")
        
        return True

def main():
    """Main entry point"""
    try:
        updater = ClaudeConfigUpdater()
        success = updater.update_tokens()
        
        if not success:
            print("\n[ERROR] Failed to update Claude Desktop config")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n[STOP]  Update cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

"""
Complete Strava MCP Server Setup
Combines OAuth setup and Claude Desktop config update in one script
"""

import os
import sys
import webbrowser
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import time
import requests
import json
from typing import Optional, Dict, Any
from pathlib import Path

# Add current directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

class OAuthCallbackHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        if self.path.startswith('/?'):
            query_params = urllib.parse.parse_qs(self.path[2:])
            
            if 'code' in query_params:
                self.server.auth_code = query_params['code'][0]
                if 'scope' in query_params:
                    self.server.scope = query_params['scope'][0]
                
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                
                success_html = """
                <html>
                <head><title>Strava OAuth Success</title></head>
                <body>
                    <h1>✅ Authorization Successful!</h1>
                    <p>You have successfully authorized the Strava MCP Server.</p>
                    <p><strong>Scope granted:</strong> {}</p>
                    <p>You can now close this window and return to your terminal.</p>
                </body>
                </html>
                """.format(getattr(self.server, 'scope', 'Unknown'))
                
                self.wfile.write(success_html.encode())
                
            elif 'error' in query_params:
                error = query_params['error'][0]
                self.server.auth_error = error
                
                self.send_response(400)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                
                error_html = """
                <html>
                <head><title>Strava OAuth Error</title></head>
                <body>
                    <h1>❌ Authorization Failed</h1>
                    <p>There was an error during authorization:</p>
                    <p><strong>Error:</strong> {}</p>
                    <p>Please close this window and try again.</p>
                </body>
                </html>
                """.format(error)
                
                self.wfile.write(error_html.encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        pass

class CompleteStravaSetup:
    """Complete Strava MCP Server setup including OAuth and Claude Desktop config"""
    
    def __init__(self):
        # OAuth settings
        self.client_id = None
        self.client_secret = None
        self.callback_port = 8080
        self.callback_url = f"http://localhost:{self.callback_port}"
        self.scope = "read,activity:read_all,activity:write,profile:read_all"
        
        # Token storage
        self.refresh_token = None
        self.access_token = None
        
        # Claude Desktop config paths
        self.claude_config_paths = [
            Path(os.path.expanduser("~")) / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json",  # Windows
            Path(os.path.expanduser("~")) / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json",  # macOS
            Path(os.path.expanduser("~")) / ".config" / "claude-desktop" / "config.json",  # Linux
        ]
        
    def load_env_variables(self):
        """Load existing environment variables"""
        env_path = Path(current_dir) / '.env'
        
        if env_path.exists():
            print(f"[FILE] Loading existing .env file from {env_path}")
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
        
        self.client_id = os.getenv('STRAVA_CLIENT_ID')
        self.client_secret = os.getenv('STRAVA_CLIENT_SECRET')
        
        return self.client_id and self.client_secret
    
    def get_client_credentials(self):
        """Get Strava client credentials from user"""
        print("\n[AUTH] Strava Application Credentials")
        print("=" * 40)
        
        if not self.client_id:
            print("\n1. Go to https://developers.strava.com/")
            print("2. Click 'Create & Manage Your App'")
            print("3. Fill in your application details")
            print(f"4. Set Authorization Callback Domain to: localhost")
            print(f"5. Set Authorization Callback URL to: {self.callback_url}")
            print()
            
            self.client_id = input("Enter your Strava Client ID: ").strip()
            self.client_secret = input("Enter your Strava Client Secret: ").strip()
        else:
            print(f"[OK] Using existing Client ID: {self.client_id}")
        
        if not self.client_id or not self.client_secret:
            print("[ERROR] Client credentials are required!")
            return False
            
        return True
    
    def run_oauth_flow(self):
        """Run the OAuth authorization flow"""
        print(f"\n[WEB] Starting OAuth flow...")
        
        # Create authorization URL
        auth_params = {
            'client_id': self.client_id,
            'response_type': 'code',
            'redirect_uri': self.callback_url,
            'approval_prompt': 'force',
            'scope': self.scope
        }
        
        auth_url = 'https://www.strava.com/oauth/authorize?' + urllib.parse.urlencode(auth_params)
        
        # Start callback server
        server = HTTPServer(('localhost', self.callback_port), OAuthCallbackHandler)
        server.auth_code = None
        server.auth_error = None
        
        server_thread = threading.Thread(target=server.serve_forever)
        server_thread.daemon = True
        server_thread.start()
        
        print(f"[WEB] Started callback server on {self.callback_url}")
        print(f"[WEB] Opening browser for Strava authorization...")
        print(f"   URL: {auth_url}")
        print(f"   Requested scopes: {self.scope}")
        print()
        print("[WAIT] Waiting for authorization... (check your browser)")
        
        try:
            webbrowser.open(auth_url)
        except Exception as e:
            print(f"[ERROR] Could not open browser automatically: {e}")
            print(f"Please manually open: {auth_url}")
        
        # Wait for callback
        timeout = 300  # 5 minutes
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if server.auth_code:
                break
            elif server.auth_error:
                print(f"[ERROR] Authorization failed: {server.auth_error}")
                server.shutdown()
                return False
            
            time.sleep(1)
        
        server.shutdown()
        
        if not server.auth_code:
            print("[TIME] Authorization timed out. Please try again.")
            return False
        
        return self.exchange_code_for_tokens(server.auth_code)
    
    def exchange_code_for_tokens(self, auth_code):
        """Exchange authorization code for tokens"""
        print("\n[TOKEN] Exchanging authorization code for tokens...")
        
        token_url = "https://www.strava.com/oauth/token"
        payload = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': auth_code,
            'grant_type': 'authorization_code'
        }
        
        try:
            response = requests.post(token_url, data=payload, timeout=30)
            response.raise_for_status()
            
            tokens = response.json()
            
            self.access_token = tokens['access_token']
            self.refresh_token = tokens['refresh_token']
            
            print("[OK] Successfully obtained tokens!")
            print(f"   Access Token: {tokens['access_token'][:10]}...")
            print(f"   Refresh Token: {tokens['refresh_token'][:10]}...")
            print(f"   Expires At: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(tokens['expires_at']))}")
            
            return tokens
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to exchange code for tokens: {e}")
            return None
    
    def test_tokens(self, access_token):
        """Test the access token"""
        print("\n[TEST] Testing access token...")
        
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
    
    def save_tokens_to_env(self, tokens):
        """Save tokens to .env file"""
        env_path = Path(current_dir) / '.env'
        
        existing_vars = {}
        if env_path.exists():
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        existing_vars[key.strip()] = value.strip()
        
        existing_vars.update({
            'STRAVA_CLIENT_ID': self.client_id,
            'STRAVA_CLIENT_SECRET': self.client_secret,
            'STRAVA_REFRESH_TOKEN': tokens['refresh_token'],
            'STRAVA_ACCESS_TOKEN': tokens['access_token'],
            'STRAVA_TOKEN_EXPIRES_AT': str(tokens['expires_at'])
        })
        
        with open(env_path, 'w') as f:
            f.write("# Strava MCP Server Configuration\n")
            f.write("# Generated automatically by setup_complete.py\n\n")
            
            for key, value in existing_vars.items():
                f.write(f"{key}={value}\n")
        
        print(f"[SAVE] Saved tokens to {env_path}")
    
    def find_claude_config_file(self):
        """Find Claude Desktop config file"""
        for config_path in self.claude_config_paths:
            if config_path.exists():
                return config_path
        return None
    
    def load_claude_config(self):
        """Load Claude Desktop configuration"""
        config_path = self.find_claude_config_file()
        if not config_path:
            print("[SKIP] Claude Desktop config file not found")
            return None, None
            
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                print(f"[OK] Found Claude Desktop config at {config_path}")
                return config, config_path
        except Exception as e:
            print(f"[ERROR] Error loading Claude config: {e}")
            return None, None
    
    def update_claude_config(self, tokens):
        """Update Claude Desktop config with tokens"""
        print("\n[CLAUDE] Updating Claude Desktop configuration...")
        
        config, config_path = self.load_claude_config()
        if not config:
            return False
            
        try:
            # Ensure the structure exists
            if 'mcpServers' not in config:
                config['mcpServers'] = {}
            
            if 'strava-mcp' not in config['mcpServers']:
                print("[ERROR] No strava-mcp server found in Claude config")
                print("[INFO] Please add the strava-mcp server to your Claude Desktop config first")
                return False
            
            if 'env' not in config['mcpServers']['strava-mcp']:
                config['mcpServers']['strava-mcp']['env'] = {}
            
            # Update tokens
            env_vars = config['mcpServers']['strava-mcp']['env']
            env_vars['STRAVA_ACCESS_TOKEN'] = tokens['access_token']
            env_vars['STRAVA_REFRESH_TOKEN'] = tokens['refresh_token']
            env_vars['STRAVA_TOKEN_EXPIRES_AT'] = str(tokens['expires_at'])
            env_vars['STRAVA_CLIENT_ID'] = self.client_id
            env_vars['STRAVA_CLIENT_SECRET'] = self.client_secret
            
            # Create backup
            backup_path = config_path.with_suffix('.json.backup')
            if config_path.exists():
                import shutil
                shutil.copy2(config_path, backup_path)
                print(f"[BACKUP] Created backup at {backup_path}")
            
            # Save updated config
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print(f"[OK] Updated Claude Desktop config at {config_path}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error updating Claude config: {e}")
            return False
    
    def run_complete_setup(self):
        """Run the complete setup process"""
        print("[START] Complete Strava MCP Server Setup")
        print("=" * 50)
        print("This script will:")
        print("1. Set up Strava OAuth credentials")
        print("2. Obtain access and refresh tokens")
        print("3. Save tokens to .env file")
        print("4. Update Claude Desktop configuration")
        print("=" * 50)
        
        # Step 1: Load existing credentials or get new ones
        if not self.load_env_variables():
            if not self.get_client_credentials():
                return False
        
        # Step 2: Run OAuth flow
        tokens = self.run_oauth_flow()
        if not tokens:
            return False
        
        # Step 3: Test tokens
        if not self.test_tokens(tokens['access_token']):
            print("[WARNING] Token test failed, but continuing with setup...")
        
        # Step 4: Save to .env file
        self.save_tokens_to_env(tokens)
        
        # Step 5: Update Claude Desktop config
        claude_updated = self.update_claude_config(tokens)
        
        # Final summary
        print("\n" + "=" * 50)
        print("🎉 Setup Complete!")
        print("=" * 50)
        print("✅ OAuth credentials configured")
        print("✅ Tokens saved to .env file")
        if claude_updated:
            print("✅ Claude Desktop config updated")
            print("\n📝 Next steps:")
            print("   • Restart Claude Desktop for changes to take effect")
            print("   • Your Strava MCP Server is ready to use!")
        else:
            print("⚠️  Claude Desktop config not updated")
            print("\n📝 Next steps:")
            print("   • Add strava-mcp server to your Claude Desktop config")
            print("   • Or run: python update_claude_config.py")
        
        print(f"\n🚀 To start the server manually: python -m mcp_server")
        
        return True

def main():
    """Main entry point"""
    try:
        setup = CompleteStravaSetup()
        success = setup.run_complete_setup()
        
        if not success:
            print("\n[ERROR] Setup failed. Please check the errors above and try again.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n[STOP] Setup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error during setup: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

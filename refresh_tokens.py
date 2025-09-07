#!/usr/bin/env python3
"""
Manual Token Refresh Command
Run this to manually refresh Strava tokens and update both .env and Claude Desktop config
"""

import sys
import os
from pathlib import Path

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def manual_token_refresh():
    """Manually refresh tokens and update both .env and Claude config"""
    print("=" * 50)
    print("Manual Strava Token Refresh")
    print("=" * 50)
    
    try:
        # Import the updater
        from update_claude_config import ClaudeConfigUpdater
        
        print("[INFO] Starting manual token refresh...")
        
        # Create updater instance and run
        updater = ClaudeConfigUpdater()
        success = updater.update_tokens()
        
        if success:
            print("\n[SUCCESS] Token refresh completed successfully!")
            print("- .env file updated")
            print("- Claude Desktop config updated")
            print("- Tokens are now fresh and valid")
        else:
            print("\n[ERROR] Token refresh failed!")
            print("You may need to run the OAuth setup again.")
            
    except Exception as e:
        print(f"\n[ERROR] An error occurred: {e}")
        print("Please check your configuration and try again.")
    
    print("=" * 50)

if __name__ == "__main__":
    manual_token_refresh()

@echo off
cd /d "c:\Users\anway\strava-mcp"
call "venv\Scripts\activate.bat"
python -m mcp_server

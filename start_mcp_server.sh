#!/bin/bash
# Strava MCP Server startup script for Unix/Linux systems

cd "$(dirname "$0")"
source venv/bin/activate
python -m mcp_server

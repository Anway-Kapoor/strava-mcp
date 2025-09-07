import sys
from .server import run_server

if __name__ == "__main__":
    try:
        print("[DEBUG] Starting MCP Server...", file=sys.stderr, flush=True)
        print("[START] MCP Server started, waiting for client...", file=sys.stderr, flush=True)
        run_server()
    except Exception as e:
        print(f"[ERROR] MCP Server failed to start: {e}", file=sys.stderr, flush=True)
        import traceback
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)
"""Run the server from a source checkout: uv run server.py"""

from notes_mcp_server import main, mcp

__all__ = ["main", "mcp"]

if __name__ == "__main__":
    main()

"""shop_server.py (Lab 13): the food shop's MCP server on stdio. Run by the client (python3 shop_server.py); it reads
requests on stdin, one per line, and writes the responses on stdout. Nothing else may be written to stdout: logs
go to stderr."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import agent  # noqa: E402
import mcpshop  # noqa: E402

if __name__ == "__main__":
    mcpshop.serve(mcpshop.Server(agent.Shop(agent.catalogue())))

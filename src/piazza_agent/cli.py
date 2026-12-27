import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Local Piazza MCP service")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("serve", "login", "confirm"):
        sub.add_parser(name)
    setup = sub.add_parser("setup", help="Register MCP server with a local agent")
    setup.add_argument("client", choices=["codex", "claude"])
    args = parser.parse_args()
    if args.command == "serve":
        from .mcp_personal import server
        os.umask(0o077)
        server.run()
    elif args.command == "login":
        from mcp_piazza.server import main as login
        login(["login"])
    elif args.command == "confirm":
        import runpy
        runpy.run_module("piazza_agent.personal", run_name="__main__")
    else:
        executable = shutil.which(args.client)
        if not executable:
            parser.error(f"Cannot find {args.client} on PATH")
        cli = str(Path(sys.argv[0]).resolve())
        if args.client == "codex":
            cmd = [executable, "mcp", "add", "piazza-agent", "--", cli, "serve"]
        else:
            cmd = [executable, "mcp", "add", "--scope", "user", "piazza-agent", "--", cli, "serve"]
        subprocess.run(cmd, check=True)
        print("Configured. Restart your agent client, then run piazza-agent login.")

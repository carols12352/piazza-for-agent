import json, os, time, uuid
from pathlib import Path
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from mcp_piazza.client import PiazzaClient
from mcp_piazza.config import Settings
from mcp_piazza.safety import INSTRUCTIONS
from mcp_piazza.tools import courses, posts, activity
from .bridge import valid, courses as labels

folder_path = Path.home() / ".config/mcp-piazza/personal"
client = PiazzaClient(Settings(anonymize_students=True, min_interval=0.5))
client.login_help = lambda problem: "Run piazza-agent login on your Mac to sign in."
server = FastMCP(
    "Piazza Private",
    instructions=INSTRUCTIONS
    + " Only stage a public question on explicit request. Publishing requires the user to confirm locally on Mac.",
)
for module in (courses, posts, activity):
    module.register(server, client)


def stage(course, folder, title, body):
    status = client.status(refresh=True)
    nid = client.resolve(course)["id"]
    c = next(x for x in labels(status) if x["id"] == nid)
    d = dict(
        course=nid,
        label=c["name"],
        uid=status["id"],
        folder=folder,
        title=title,
        body=body,
    )
    if not valid(d, c):
        raise ToolError("Check the folder and content. Titles are limited to 150 characters and bodies to 5000.")
    d["expires"] = time.time() + 600
    folder_path.mkdir(mode=0o700, parents=True, exist_ok=True)
    pending = folder_path / "pending"
    if pending.exists():
        try:
            if json.loads(pending.read_text()).get("expires", 0) <= time.time():
                pending.unlink(missing_ok=True)
        except (OSError, ValueError, TypeError):
            pass
    tmp = folder_path / uuid.uuid4().hex
    tmp.write_text(json.dumps(d))
    try:
        os.link(tmp, pending)
    except FileExistsError:
        raise ToolError("A draft is already pending. Review or cancel it on your Mac.")
    finally:
        tmp.unlink()
    return "Draft saved locally, not published. Run piazza-agent confirm on your Mac to review it within 10 minutes."


@server.tool(
    annotations={
        "readOnlyHint": False,
        "destructiveHint": False,
        "openWorldHint": False,
    }
)
def prepare_post(course: str, folder: str, title: str, body: str) -> str:
    """Stage one named class-wide Piazza question on this Mac ONLY on explicit request. Never publishes. Use exact folder. Plain text only."""
    return stage(course, folder, title, body)


if __name__ == "__main__":
    os.umask(0o077)
    server.run()

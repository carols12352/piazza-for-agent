# Piazza Agent Local

[中文](README.zh-CN.md)

Piazza Agent connects your local AI agent to your Piazza courses. Ask it to find a post, catch you up on a discussion, or draft a question. When you're ready to post, review and confirm the draft on your Mac.

## Get started

You'll need macOS, Python 3.11 or newer, and an MCP client such as Codex CLI or Claude Code.

1. Download and unzip the [latest release](https://github.com/carols12352/piazza-agent-local/releases/latest).
2. Double-click `install.command`, then choose your agent. The installer downloads the dependencies, connects the MCP server, and opens a sign-in page.
3. Sign in with your Piazza account or browser session, then restart your agent.

The installer puts the CLI at `~/.local/bin/piazza-agent`. If that directory isn't on your PATH, use the full path. You can also install into an existing Python 3.11+ environment with `python3 -m pip install .`.

## Commands

```text
piazza-agent login         Open local login
piazza-agent setup codex   Register with Codex CLI
piazza-agent setup claude  Register with Claude Code
piazza-agent serve         Run the MCP stdio server
piazza-agent confirm       Review and confirm a prepared draft locally
```

For another MCP client, use the absolute path to `piazza-agent` as the command and `["serve"]` as its arguments. If a server named `piazza-agent` already exists in your client, check that configuration before running setup again.

## Reading and posting

Try asking your agent to find recent course announcements or read a particular thread. Opening a post may mark it as read.

To ask a question, have the agent prepare a draft, then run `piazza-agent confirm` on the same Mac. You can check the course, folder, title, and text before posting. Drafts expire after 10 minutes. Posts are named and visible to the class. Writing replies, anonymous or private posts, and attachments isn't supported yet.

Reading and drafting have been tested with a real Piazza account. Publishing has been tested with a mock, and live posting is still unverified. If a publishing attempt returns an unclear result, check Piazza before trying again.

## How it works

Your Piazza session stays in `~/.config/mcp-piazza/cookies.json`, with file permissions limited to your user. Course content returned to your agent may be sent to its provider. The CLI itself doesn't call an OpenAI model API.

The MCP server runs locally. To use it from ordinary ChatGPT, you'll need to set up a remote MCP connection or tunnel separately.

Piazza Agent uses an unofficial Piazza interface. See [Piazza's terms](https://legacy.piazza.com/legal/terms) for its rules on access. The interface may change or stop working.

## License and credits

This project is MIT licensed. It builds on [mcp-piazza](https://github.com/jadenpxrk/mcp-piazza) by jadenpxrk and [piazza-api](https://github.com/hfaran/piazza-api) by Hamza Faran, Philip Mallory, and Ben Cook. Their license notices are in [NOTICE.md](NOTICE.md).

# Piazza Agent Local

[中文说明](README.zh-CN.md)

A local MCP server for personal use with Piazza. An agent can list courses, search and read posts, and prepare a question. Posting requires your confirmation on the Mac.

This project uses an unofficial Piazza interface and is not affiliated with Piazza. Check [Piazza's terms](https://legacy.piazza.com/legal/terms) before use. The interface may change or stop working.

## Install on macOS

1. Install Python 3.11 or newer and a local MCP client such as Codex CLI or Claude Code.
2. Download and extract the release archive. Double-click `install.command` and select your client. The installer downloads dependencies, creates a virtual environment in `~/.local/share/piazza-agent`, registers the MCP server, and opens a local sign-in page.
3. Sign in with Piazza credentials or a browser session, then restart the agent client.

The installer creates `~/.local/bin/piazza-agent`. If this directory is not on your PATH, use the full path. If a server named `piazza-agent` is already configured, check that configuration before running setup again. You may also install with `python3 -m pip install .` in an existing Python 3.11+ environment.

```text
piazza-agent login         Open local login
piazza-agent setup codex   Register with Codex CLI
piazza-agent setup claude  Register with Claude Code
piazza-agent serve         Run the MCP stdio server
piazza-agent confirm       Review and confirm a prepared draft locally
```

For another stdio MCP client, set its command to the absolute path of `piazza-agent` and its arguments to `["serve"]`.

## Posting and privacy

Ask the agent to prepare a question, then run `piazza-agent confirm` on the same Mac. Review the course, folder, title, body, and audience before confirming. Questions are named and visible to the class. Drafts expire after 10 minutes. If the result of publishing is unclear, check Piazza before retrying. Anonymous or private posts, replies, and attachments are not supported for writing. Reading and draft creation were tested against a real account. Publishing has only been tested with a mock, so live posting remains unverified.

The Piazza session is saved locally in `~/.config/mcp-piazza/cookies.json`, with permissions limited to your user. Course data returned to an agent may be sent to the provider of that agent. Reading a post may mark it as read. This CLI does not itself call a paid OpenAI model API.

The server is local. Ordinary ChatGPT requires a separate remote MCP connection or tunnel, which this package does not configure.

## License and acknowledgments

The project is MIT licensed. It builds on [mcp-piazza](https://github.com/jadenpxrk/mcp-piazza) by jadenpxrk and [piazza-api](https://github.com/hfaran/piazza-api) by Hamza Faran, Philip Mallory and Ben Cook. Their license notices are included in [NOTICE.md](NOTICE.md).

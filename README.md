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

## Use it in ChatGPT with a tunnel

A local agent can help connect this server to ChatGPT using [OpenAI Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels). You need access to OpenAI Platform tunnel settings and a ChatGPT account or workspace that can add a custom MCP server. OpenAI's [availability guidance](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) describes workspace access. Personal account availability can differ, so check what your account shows.

Install Piazza Agent and sign in first. Give your local agent terminal and browser access, then paste:

```text
Help me connect Piazza Agent Local to ChatGPT using OpenAI Secure MCP Tunnel.
Follow https://developers.openai.com/api/docs/guides/secure-mcp-tunnels.
Use the installed piazza-agent executable with the serve argument as the local
stdio MCP server. Reuse existing configuration where appropriate.

Guide me through creating a tunnel associated with my ChatGPT workspace,
installing and running tunnel-client, and adding it as a custom MCP server in
ChatGPT. Ask me to enter credentials myself and never print or commit keys.
Verify tunnel readiness and test list_courses from ChatGPT. Explain how to
restart the tunnel and how to review a draft with piazza-agent confirm. Do not
post anything or invoke a paid model API during setup.
```

Create the tunnel in Platform with the appropriate organization and ChatGPT workspace. The runtime key needs Tunnels Read and Use; creating a tunnel requires Read and Manage. Keep `tunnel-client` running on the Mac when you use the ChatGPT connection. In ChatGPT, add a custom MCP server, select Tunnel, choose your tunnel, and select the resulting plugin in a conversation. Availability and permissions depend on the account and workspace.

A local agent or ChatGPT may use the model allowance or API billing of the service you choose. ChatGPT and API billing are separate. The tunnel runtime key authenticates the connection; it does not by itself mean a paid model API was called. Check current pricing and your account settings for any applicable tunnel charges.

## License and credits

This project is MIT licensed. It builds on [mcp-piazza](https://github.com/jadenpxrk/mcp-piazza) by jadenpxrk and [piazza-api](https://github.com/hfaran/piazza-api) by Hamza Faran, Philip Mallory, and Ben Cook. Their license notices are in [NOTICE.md](NOTICE.md).

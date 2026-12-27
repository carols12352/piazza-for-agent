# Piazza Agent Local

[English](README.md)

Piazza Agent 让本地 AI agent 访问你的 Piazza 课程。你可以让它查找帖子、整理讨论，或者起草一个问题。准备发帖时，在 Mac 上查看并确认草稿即可。

## 开始使用

你需要一台 Mac、Python 3.11 或更新版本，以及 Codex CLI、Claude Code 等 MCP 客户端。

1. 下载并解压[最新发行版](https://github.com/carols12352/piazza-agent-local/releases/latest)。
2. 双击 `install.command`，选择你使用的 agent。安装程序会下载依赖、连接 MCP 服务并打开登录页面。
3. 使用 Piazza 账号或浏览器会话登录，然后重启 agent。

CLI 安装在 `~/.local/bin/piazza-agent`。如果该目录不在 PATH 中，请使用完整路径。也可以在已有的 Python 3.11+ 环境中运行 `python3 -m pip install .`。

## 命令

```text
piazza-agent login         打开本地登录页面
piazza-agent setup codex   注册到 Codex CLI
piazza-agent setup claude  注册到 Claude Code
piazza-agent serve         启动 stdio MCP 服务
piazza-agent confirm       在本机查看并确认草稿
```

使用其他 MCP 客户端时，将命令设为 `piazza-agent` 的绝对路径，参数设为 `["serve"]`。如果客户端中已有名为 `piazza-agent` 的服务，运行 setup 前请先检查已有配置。

## 阅读和发帖

可以让 agent 查找课程公告，或者读取某个讨论串。打开帖子可能会将它标记为已读。

发帖时，先让 agent 起草问题，再在同一台 Mac 上运行 `piazza-agent confirm`。发布前可以核对课程、分类、标题和正文。草稿在 10 分钟后过期。帖子为实名，整个班级都能看到。目前还不支持发布回复、匿名或私密帖子，以及附件。

读取和起草已使用真实 Piazza 账号测试。发布功能经过了模拟测试，还没有验证真实发布。如果一次发布没有返回明确结果，请先到 Piazza 查看，再决定是否重试。

## 工作方式

Piazza 会话保存在本机 `~/.config/mcp-piazza/cookies.json`，文件权限限当前用户。返回给 agent 的课程内容可能会发送给其服务提供商。CLI 本身不会调用 OpenAI 模型 API。

MCP 服务运行在本机。如果要在普通 ChatGPT 聊天中使用，需要另外配置远程 MCP 连接或隧道。

Piazza Agent 使用非官方 Piazza 接口。有关访问规则，请查看 [Piazza 条款](https://legacy.piazza.com/legal/terms)。接口可能变化或停止工作。

## 许可证与致谢

本项目采用 MIT 许可证，基于 jadenpxrk 的 [mcp-piazza](https://github.com/jadenpxrk/mcp-piazza) 和 Hamza Faran、Philip Mallory、Ben Cook 的 [piazza-api](https://github.com/hfaran/piazza-api)。原项目的许可声明见 [NOTICE.md](NOTICE.md)。

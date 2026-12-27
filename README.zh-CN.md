# Piazza Agent Local

[English](README.md)

这是个人使用的本地 Piazza MCP 服务。Agent 可以列出课程、搜索和阅读帖子，以及准备问题草稿。发帖需要用户在 Mac 上确认。

本项目使用非官方 Piazza 接口，与 Piazza 无关联。使用前请查看 [Piazza 条款](https://legacy.piazza.com/legal/terms)。接口可能发生变化或停止工作。

## 在 macOS 上安装

1. 安装 Python 3.11 或更新版本，以及 Codex CLI、Claude Code 等本地 MCP 客户端。
2. 下载并解压发行包，双击 `install.command`，选择客户端。安装程序会下载依赖、在 `~/.local/share/piazza-agent` 创建虚拟环境、注册 MCP 服务并打开本地登录页面。
3. 使用 Piazza 账号或浏览器会话登录，然后重启 agent 客户端。

安装程序会创建 `~/.local/bin/piazza-agent`。如果该目录不在 PATH 中，请使用完整路径。如果已有同名 MCP 服务，请先检查已有配置。也可在已有的 Python 3.11+ 环境中进入项目目录运行 `python3 -m pip install .`。

```text
piazza-agent login         打开本地登录页面
piazza-agent setup codex   注册到 Codex CLI
piazza-agent setup claude  注册到 Claude Code
piazza-agent serve         启动 stdio MCP 服务
piazza-agent confirm       在本机查看并确认草稿
```

其他支持 stdio MCP 的客户端可将命令设为 `piazza-agent` 的绝对路径，参数设为 `["serve"]`。

## 发帖和隐私

让 agent 准备问题后，在同一台 Mac 上运行 `piazza-agent confirm`。确认前请核对课程、分类、标题、正文和发布范围。问题为实名且全班可见，草稿 10 分钟后过期。如果发布结果不明确，请先到 Piazza 检查，避免重复发布。目前不支持发布匿名或私密帖子、回复及附件。读取和创建草稿已用真实账号测试，发布功能只经过模拟测试，真实发布尚未验证。

Piazza 会话保存在本机的 `~/.config/mcp-piazza/cookies.json`，文件权限限当前用户。返回给 agent 的课程内容可能发送给该 agent 的服务提供商。阅读帖子可能将其标记为已读。CLI 本身不会调用付费 OpenAI 模型 API。

此服务运行在本机。普通 ChatGPT 需要另行配置远程 MCP 或隧道，本安装包不负责该配置。

## 许可证与致谢

本项目采用 MIT 许可证，基于 jadenpxrk 的 [mcp-piazza](https://github.com/jadenpxrk/mcp-piazza) 及 Hamza Faran、Philip Mallory、Ben Cook 的 [piazza-api](https://github.com/hfaran/piazza-api)。许可声明详见 [NOTICE.md](NOTICE.md)。

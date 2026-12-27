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

## 通过隧道在 ChatGPT 中使用

你可以让本地 agent 帮你用 [OpenAI Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels) 把服务接入 ChatGPT。你需要能访问 OpenAI Platform 的隧道设置，并且 ChatGPT 账号或工作区需要支持添加自定义 MCP 服务。OpenAI 的[使用说明](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)列出了工作区权限，个人账号能否使用请以实际界面为准。

先安装 Piazza Agent 并登录。给本地 agent 终端和浏览器访问权限，然后把下面的内容发给它：

```text
帮我通过 OpenAI Secure MCP Tunnel 把 Piazza Agent Local 接入 ChatGPT。
请遵循 https://developers.openai.com/api/docs/guides/secure-mcp-tunnels。
本地 stdio MCP 服务使用已安装的 piazza-agent 可执行文件，参数为 serve。
如果已有配置，请根据实际情况复用。

请引导我创建关联到目标 ChatGPT 工作区的隧道，安装并运行 tunnel-client，
然后在 ChatGPT 中添加自定义 MCP 服务。需要凭据时让我自己输入，
不要输出或提交密钥。请验证隧道就绪，并从 ChatGPT 测试 list_courses。
说明如何重启隧道，以及如何用 piazza-agent confirm 查看草稿。
配置过程中不要发帖，也不要调用付费模型 API。
```

在 Platform 中创建隧道时，要关联正确的组织和 ChatGPT 工作区。运行时密钥需要 Tunnels Read 和 Use 权限，创建隧道需要 Read 和 Manage 权限。在 ChatGPT 中使用时，Mac 上的 `tunnel-client` 需要保持运行。添加自定义 MCP 服务时选择 Tunnel 和对应隧道，然后在聊天中选中创建的插件。实际入口和权限取决于账号和工作区。

本地 agent 和 ChatGPT 的查询可能占用所选服务的模型额度，或按其 API 计费。ChatGPT 订阅和 API 是分开计费的。隧道运行时密钥用于连接认证，本身不等于调用了付费模型 API。隧道是否另有费用，请查看当时的价格和账号设置。

## 许可证与致谢

本项目采用 MIT 许可证，基于 jadenpxrk 的 [mcp-piazza](https://github.com/jadenpxrk/mcp-piazza) 和 Hamza Faran、Philip Mallory、Ben Cook 的 [piazza-api](https://github.com/hfaran/piazza-api)。原项目的许可声明见 [NOTICE.md](NOTICE.md)。

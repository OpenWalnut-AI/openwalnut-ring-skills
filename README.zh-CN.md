# OpenWalnut 智能戒指接入 Skill

[English](README.md) · [官网文档](https://docs.openwalnut.ai/docs/voice-ring/overview) · [交互式评审页](docs/OpenWalnut-Ring-Setup-Review-v0.2.0.html)

**v0.2.0 预览版**。让本地 Codex、Claude Code 或 OpenCode 根据开发环境，帮助用户选择 SDK、补齐依赖、构建 Demo 或接入现有 App，再验证戒指连接和重连。

## 第一次使用

需要本仓库的读取权限。获取 SDK 还需要对应私有仓库权限，或团队提供的可信制品。本仓库不包含 SDK 二进制或开发者凭据。

先在终端进入想使用 Skill 的业务项目目录。以下命令把本仓库单独下载到用户主目录，再把 Skill 装入当前项目。如果已克隆，跳过第一行，使用实际路径。

```sh
git clone https://github.com/OpenWalnut-AI/openwalnut-ring-skills.git "$HOME/openwalnut-ring-skills"
installer="$HOME/openwalnut-ring-skills/openwalnut-ring-setup-v0.2.0.py"
python3 -I "$installer" --agent codex
python3 -I "$installer" --agent codex --apply
```

安装器使用 Python 3.9 及以上版本，无需第三方包。第三行只预览，第四行才写入。Windows PowerShell 示例见 [English](README.md#quick-start)。根据实际使用的工具替换 `--agent` 后的参数。

| 本地工具 | 参数 | 默认项目目录 |
| --- | --- | --- |
| Codex | `codex` | `.agents/skills/openwalnut-ring-setup/` |
| Claude Code | `claude` | `.claude/skills/openwalnut-ring-setup/` |
| OpenCode | `opencode` | `.opencode/skills/openwalnut-ring-setup/` |

希望在所有项目中使用时加 `--scope user`。OpenCode 也能识别另外两个目录，避免重复安装。已有文件不同，安装器会停止，先比较差异并保留本地修改。

没有 Python 时，可以将[整个 Skill 目录](skills/openwalnut-ring-setup/)复制到表中的对应位置，也可以把[单文件接入指南](docs/OpenWalnut-Ring-Agent-v0.2.0.md)交给本地 Agent。部分 SDK 的构建脚本仍需要 Python 3。

## 在项目中新开会话

可直接发送以下请求。

> 请使用 openwalnut-ring-setup 检查本机和项目，帮我用 iPhone 跑通官方 Demo。只使用我确认的 Personal Team。安装系统软件前先说明影响。连接后读取电量或固件，断开重连再读一次。

也可以说“只做本地只读检查，不下载、不写文件、不连接硬件”，或者指定现有 App 和目标模块。

## 选择平台

| SDK | Agent 可用的目标名 |
| --- | --- |
| 原生手机 | `ios`、`android` |
| 原生桌面 | `macos`、`windows` |
| Flutter | `flutter-ios`、`flutter-android`、`flutter-macos`、`flutter-windows` |
| React Native | `rn-ios`、`rn-android` |

[构建路径](skills/openwalnut-ring-setup/references/builds.md)列出了核对过的提交、依赖和产物。开发电脑与目标设备分开判断。比如 Windows 原生 Demo 的预编译包自带运行时，构建源码时才需要 .NET 8 SDK。原生 iOS 和 RN iOS 需要真机。

## 验收与隐私

安装器只放置 Skill。实际接入由具备本地终端和项目权限的 Agent 执行。用户需要亲自处理登录、系统信任、授权和物理操作。测试时让戒指只连接一个客户端，必要时先断开 ChipletRing。

构建成功、离线会话、真实戒指连接和业务 App 验收分别记录。录音和健康测量另行征得同意。不要提交原始日志、设备标识、录音、健康数据和签名文件。详见[验收标准](skills/openwalnut-ring-setup/references/acceptance.md)和[故障处理](skills/openwalnut-ring-setup/references/troubleshooting.md)。

## 维护与测试

从仓库根目录运行以下离线检查，需要 Python 3.9+ 和 Git。

```sh
python3 -I tools/build_installer.py --check
python3 -I -m unittest discover -s tests -v
```

修改 `skills/openwalnut-ring-setup/` 后，运行 `python3 -I tools/build_installer.py` 更新安装器，并同步核对版本说明和摘要。离线测试使用临时目录和模拟设备数据，真实设备与客户端需要独立验收。

# OpenWalnut Ring Skills

[简体中文](README.zh-CN.md) · [SDK documentation](https://docs.openwalnut.ai/docs/voice-ring/overview) · [Skill instructions](skills/openwalnut-ring-setup/SKILL.md)

**v0.2.0 preview** · Set up the OpenWalnut Voice Ring SDK with Codex, Claude Code or OpenCode. The agent can inspect the development machine, select the SDK, check dependencies, build a demo or integrate a host app, and guide the first Bluetooth connection and reconnect.

## Quick start

Use a local coding agent with access to your project and development tools. You need GitHub access to this repository and, separately, to the SDK or an approved distribution for your target. This repository contains no vendor binaries or credentials.

From the project where you want to use the skill, clone this repository into a separate directory. The following macOS or Linux example previews a Codex installation and then installs into the current project. If the checkout already exists, use its actual path and skip the clone.

```sh
git clone https://github.com/OpenWalnut-AI/openwalnut-ring-skills.git "$HOME/openwalnut-ring-skills"
installer="$HOME/openwalnut-ring-skills/openwalnut-ring-setup-v0.2.0.py"
python3 -I "$installer" --agent codex
python3 -I "$installer" --agent codex --apply
```

For Windows PowerShell, with the Python launcher installed, use the following example.

```powershell
git clone https://github.com/OpenWalnut-AI/openwalnut-ring-skills.git "$HOME\openwalnut-ring-skills"
$installer = "$HOME\openwalnut-ring-skills\openwalnut-ring-setup-v0.2.0.py"
py -3 -I $installer --agent codex
py -3 -I $installer --agent codex --apply
```

Select one agent by replacing `codex` in the installer command. The installer uses Python 3.9+ with the standard library, runs offline and only writes when given `--apply`. Use `--scope user` for a home-directory installation, or `--project <directory>` for an explicit project. The installer refuses to overwrite a different copy.

| Agent | Argument | Default project directory |
| --- | --- | --- |
| Codex | `--agent codex` | `.agents/skills/openwalnut-ring-setup/` |
| Claude Code | `--agent claude` | `.claude/skills/openwalnut-ring-setup/` |
| OpenCode | `--agent opencode` | `.opencode/skills/openwalnut-ring-setup/` |

OpenCode can also discover the other two directories. Avoid duplicate installations. Without Python, copy the complete [skill folder](skills/openwalnut-ring-setup/) into the appropriate skills directory or give the agent the [standalone guide](docs/OpenWalnut-Ring-Agent-v0.2.0.md). Some SDK build scripts separately require Python 3.

Open the project in a new agent session and ask:

> Use openwalnut-ring-setup to inspect this project and help me run the iOS demo on my iPhone. Use only my confirmed Personal Team. Tell me what needs to change before installing system software. Verify a fresh device read after reconnecting.

The installer only places the skill. The agent handles setup after invocation. For a read-only assessment, request an environment check without downloads, edits or device access.

## Targets

| Family | Target keys | Notes |
| --- | --- | --- |
| iOS | `ios` | macOS, Xcode, iOS 15+ on a physical arm64 iPhone |
| Android | `android` | Java 17, Android SDK 36, minimum API 24 |
| Swift desktop | `macos` | macOS 12+, Swift 5.9+, Apple Silicon or Intel |
| C# desktop | `windows` | Windows 10 2004+ or 11 x64. .NET 8 SDK for source builds |
| Flutter | `flutter-android`, `flutter-ios`, `flutter-macos`, `flutter-windows` | Demo reference Flutter 3.38.4 and Dart 3.10.3 or later within 3.x |
| React Native | `rn-android`, `rn-ios` | Native bridge required. Reviewed iOS demo targets 15.1+ |

See [reviewed build routes](skills/openwalnut-ring-setup/references/builds.md) and [revision metadata](skills/openwalnut-ring-setup/references/revisions.json) for the exact source snapshots and platform-specific commands. Review local changes if a snapshot differs. Do not reset a user's working tree to match a reference.

## Verification and privacy

A build, an offline session, a working demo and an integrated host application have separate acceptance criteria. To verify hardware, select the intended ring, wait for a real connection and fresh data, disconnect, reconnect and read again. The agent needs the user's help with account access, trust dialogs, permissions and physical actions. Recording and measurements require separate consent.

Keep logs, signing credentials, health data, identifiers and audio private. See [acceptance](skills/openwalnut-ring-setup/references/acceptance.md) and [troubleshooting](skills/openwalnut-ring-setup/references/troubleshooting.md). The [interactive review](docs/OpenWalnut-Ring-Setup-Review-v0.2.0.html) is an offline route simulator. Download and open it in a browser.

## Development

The canonical skill lives in `skills/openwalnut-ring-setup/`. Edit the sources there. The standalone installer is generated with the template in `tools/`. From this repository root, use Python 3.9+ and Git for the offline checks.

```sh
python3 -I tools/build_installer.py --check
python3 -I -m unittest discover -s tests -v
```

After source changes, run `python3 -I tools/build_installer.py` to rebuild, review the diff and update any versioned guides and checksums. Tests use temporary files, simulated device data and a disposable local Git repository. They do not install SDK packages, run native IDEs or certify hardware compatibility.

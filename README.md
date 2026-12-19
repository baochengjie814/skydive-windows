# Skydive Windows MCP

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[简体中文](#简体中文) · [English](#english)

## 简体中文

通过 `computer_delegate(goal)`，你可以在 Codex 对话中把一条桌面任务交给 Windows 上的官方 Skydive。Python MCP 服务接收任务，C# 助手将文字提交到 Skydive 浮窗。仓库还提供可选的[中文 Codex Skill](skills/skydive-windows/SKILL.md)。

这是独立的社区项目，与 OpenAI 无隶属关系。

> [!WARNING]
> Skydive 会共享当前屏幕、操作前台应用并消耗账号额度。输入助手会通过 Windows UAC 请求管理员权限，请先检查源码并自行编译。任务文字会出现在进程命令行中，请勿输入密码、令牌或其他敏感信息。操作期间请留意屏幕，必要时点击 Skydive 的 **Stop**。

### 环境要求

- Windows x64，已安装 Microsoft Store 版 `OpenAI.Codex`。请确认账号有权使用 Skydive，完成首次设置，并手动提交一条文字任务。
- 助手只识别 `C:\Program Files\WindowsApps` 下符合预期路径的 x64 安装包。客户端升级或控件变化可能影响识别。
- 64 位 Python 3.11 或更高版本（含 pip 和 venv），以及 Windows .NET Framework 4 提供的 C# 编译器和 UI Automation 程序集。手动安装还需要 Git 和 Codex CLI。

### 一键安装

1. [下载 Windows x64 安装包](https://github.com/baochengjie814/skydive-windows/releases/latest/download/skydive-windows-x64.zip)，将整个 ZIP 解压到本地。
2. 用平时运行 Codex 的账户双击 **Install.cmd**。脚本会联网下载 Python 依赖，编译助手，通过桌面版自带的 CLI 注册 MCP，并安装中文 Skill。无需以管理员身份启动安装器。
3. 看到 `MCP OK: computer_delegate` 和 `Installed in` 后重启 Codex。打开计算器，输入「用 $skydive-windows 计算 123 × 456」。

默认安装到 `~/.codex/tools/skydive-windows` 和 `~/.codex/skills/skydive-windows`，也支持自定义 `CODEX_HOME`。安装完成后可移除解压目录。若同名 MCP 指向其他路径或 Skill 内容不同，脚本会中止，请先检查并备份已有安装。安装自检不会共享屏幕。

### 手动安装

在普通权限的 PowerShell 中运行以下命令。Codex 会使用项目目录中的文件，注册后请保留该目录。

```powershell
git clone https://github.com/baochengjie814/skydive-windows.git
Set-Location skydive-windows
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
codex mcp add skydive-windows -- "$PWD\.venv\Scripts\python.exe" -I -X utf8 "$PWD\server.py"
codex mcp get skydive-windows
```

可选安装中文 Skill。若目标目录已存在，脚本会跳过复制，请手动比较两个版本。

```powershell
$dest = Join-Path $HOME '.codex\skills\skydive-windows'
if (!(Test-Path $dest)) {
    New-Item -ItemType Directory -Path $dest | Out-Null
    Copy-Item .\skills\skydive-windows\SKILL.md $dest
}
```

重启 Codex 或新建会话。打开计算器，然后在 Codex 中试试这条指令。

> 用 Skydive 操作已打开的计算器，计算 123 × 456，显示结果后停止。

如果安装了 Skill，也可以在提示词中使用 `$skydive-windows`。请核对计算器是否显示 **56088**。

### 验证

在仓库根目录运行测试。需要支持实验性 MCP 调用的 Codex 桌面服务，实测还需要带 Tkinter 的 Python。

**空任务测试**会确认 MCP 拒绝空指令，不会启动屏幕共享。

```powershell
$codex = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
python -X utf8 codex_test.py $codex
```

**桌面实测**会共享屏幕并消耗额度。Skydive 会在本地测试窗口中输入随机数字，再点击 **Verify**。终端输出 `MATCH + CLICK` 表示窗口收到了正确的数字和点击。

```powershell
$codex = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
python -X utf8 live.py $codex
```

### 如何判断任务是否完成

- 助手检查输入值、窗口焦点和 **Stop** 按钮的状态。按钮消失后，请到目标应用中核对实际结果。
- 超时后，Skydive 可能仍在操作。请先检查任务状态，避免重复提交。
- 如果检测到已有草稿，助手会保留原文。请先在官方浮窗中处理草稿。

### 卸载

运行 `codex mcp remove skydive-windows`，退出 Codex 后移除本项目的 Skill 和一键安装目录。若未单独安装 CLI，请用下方命令取消注册。

```powershell
& (Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe') mcp remove skydive-windows
```

### 许可证与致谢

本项目采用 [MIT 许可证](LICENSE)。工具接口设计参考了 [MiniSkydive](https://github.com/MiG-NJU/MiniSkydive/tree/main/plugin/skydive-computer-use)。本仓库不分发 Skydive 客户端或账号凭据。

---

## English

Use `computer_delegate(goal)` to send a desktop task from a Codex conversation to the official Skydive app on Windows. A Python MCP server receives the task, and a C# helper submits the text through the Skydive floating bar. An optional [Codex skill in Chinese](skills/skydive-windows/SKILL.md) is included.

This independent community project is unaffiliated with OpenAI.

> [!WARNING]
> Skydive shares your screen, controls foreground apps, and uses your account quota. The input helper requests administrator privileges through Windows UAC. Review the source and build it locally. Task text appears on the process command line, so keep passwords, tokens, and other sensitive information out of prompts. Watch the screen and click **Stop** in Skydive if you need to intervene.

### Requirements

- Windows x64 with the Microsoft Store version of `OpenAI.Codex`. Confirm your account has Skydive access, complete setup, and try a typed task manually.
- The helper recognizes only the expected x64 package path under `C:\Program Files\WindowsApps`. Client updates or changes to UI controls may affect detection.
- 64-bit Python 3.11 or newer with pip and venv, plus the C# compiler and UI Automation assemblies included with .NET Framework 4 on Windows. Manual installation also requires Git and the Codex CLI.

### One-click installation

1. [Download the Windows x64 installer](https://github.com/baochengjie814/skydive-windows/releases/latest/download/skydive-windows-x64.zip) and extract the entire ZIP.
2. Double-click **Install.cmd** as your regular Codex user. It downloads Python dependencies, builds the helper, registers the MCP server with the bundled desktop CLI, and installs the Chinese skill. The installer needs no administrator privileges.
3. Once you see `MCP OK: computer_delegate` and `Installed in`, restart Codex. Open Calculator and ask Codex to “Use $skydive-windows to calculate 123 × 456.”

The installer uses `~/.codex/tools/skydive-windows` and `~/.codex/skills/skydive-windows` by default and respects `CODEX_HOME`. You can remove the extracted folder afterward. If the same MCP name points elsewhere or the skill differs, installation stops so you can review and back up the existing files. The self-test does not share your screen.

### Manual installation

Run these commands in a regular, non-elevated PowerShell window. Keep the project directory in place after registration because Codex uses the files there.

```powershell
git clone https://github.com/baochengjie814/skydive-windows.git
Set-Location skydive-windows
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
codex mcp add skydive-windows -- "$PWD\.venv\Scripts\python.exe" -I -X utf8 "$PWD\server.py"
codex mcp get skydive-windows
```

To install the optional Chinese-language skill, run the following commands. If the destination already exists, the script skips the copy so you can compare the versions manually.

```powershell
$dest = Join-Path $HOME '.codex\skills\skydive-windows'
if (!(Test-Path $dest)) {
    New-Item -ItemType Directory -Path $dest | Out-Null
    Copy-Item .\skills\skydive-windows\SKILL.md $dest
}
```

Restart Codex or start a new session. Open Calculator and try this prompt in Codex.

> Use Skydive to calculate 123 × 456 in the open Calculator window. Stop when the result appears.

If you installed the skill, you can also invoke it with `$skydive-windows`. Check that Calculator displays **56088**.

### Verification

Run the tests from the repository root. Both require a Codex desktop app server that supports experimental MCP calls. The live test also requires Python with Tkinter.

**Empty task test.** This checks that the MCP server rejects an empty prompt without starting screen sharing.

```powershell
$codex = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
python -X utf8 codex_test.py $codex
```

**Live desktop test.** This shares your screen and uses quota. Skydive enters a random number in a local test window and clicks **Verify**. The terminal prints `MATCH + CLICK` when the window receives the correct number and click.

```powershell
$codex = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
python -X utf8 live.py $codex
```

### Checking task completion

- The helper checks the input text, window focus, and **Stop** button state. When the button disappears, verify the result in the target app.
- Skydive may still be working after a timeout. Check the task before sending it again.
- The helper preserves existing drafts. Handle any draft in the Skydive floating bar before submitting another task.

### Uninstall

Run `codex mcp remove skydive-windows`, quit Codex, then remove the project's skill and one-click installation directories. If you do not have a standalone CLI, unregister the server with the bundled CLI instead.

```powershell
& (Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe') mcp remove skydive-windows
```

### License and acknowledgments

Released under the [MIT License](LICENSE). The tool interface draws on [MiniSkydive](https://github.com/MiG-NJU/MiniSkydive/tree/main/plugin/skydive-computer-use). This repository does not distribute the Skydive client or account credentials.

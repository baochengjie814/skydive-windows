# Skydive Windows MCP

让 Codex 通过 `computer_delegate(goal)` 把一条桌面任务交给 Windows 上的官方 Skydive。仓库包含 Python MCP 服务、C# 输入助手和中文 Codex Skill。这是非官方社区项目，与 OpenAI 无隶属关系。

**运行前请注意**：Skydive 会共享当前屏幕、控制前台并消耗账号额度。输入助手通过 Windows UAC 申请管理员权限，运行前请检查源码并自行编译。任务文字会出现在进程命令行中，切勿包含密码、令牌或其他敏感信息。请留意操作过程，必要时点击 Skydive 的 Stop。

## 环境

- Windows x64，已安装 Microsoft Store 版 OpenAI.Codex，具备 Skydive 使用资格并完成首次设置。请先手动测试一条文字任务。
- 当前助手只匹配安装在 `C:\Program Files\WindowsApps` 下的指定 x64 包路径。客户端升级或控件变化可能影响识别。
- Python 3.12、Codex CLI，以及 Windows .NET Framework 4 自带的 C# 编译器和 UI Automation 程序集。

## 安装

在普通权限 PowerShell 中运行以下命令。注册后请保留项目目录。

```powershell
git clone https://github.com/baochengjie814/skydive-windows.git
Set-Location skydive-windows
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
codex mcp add skydive-windows -- "$PWD\.venv\Scripts\python.exe" -I -X utf8 "$PWD\server.py"
codex mcp get skydive-windows
```

可选安装中文 Skill。已有同名目录时请先比较内容。

```powershell
$dest = Join-Path $HOME '.codex\skills\skydive-windows'
if (!(Test-Path $dest)) {
    New-Item -ItemType Directory -Path $dest | Out-Null
    Copy-Item .\skills\skydive-windows\SKILL.md $dest
}
```

重启 Codex 或新建会话，然后输入：

> 用 $skydive-windows 操作已打开的计算器，计算 123 × 456，显示结果后停止。

## 验证

在仓库根目录运行。第一项测试只发送空任务以检查拒绝行为。第二项会共享屏幕并让 Skydive 在本地测试窗口输入随机数字和点击 Verify。需要带 Tkinter 的 Python 和支持实验性 MCP 调用的 Codex 桌面服务。

```powershell
$codex = Join-Path (Get-AppxPackage OpenAI.Codex).InstallLocation 'app\resources\codex.exe'
python -X utf8 codex_test.py $codex
python -X utf8 live.py $codex
```

出现 `MATCH + CLICK` 表示测试窗口收到了正确的数字和点击。日常任务中，助手只检查输入值、焦点和 Stop 控件。Stop 消失无法证明目标任务成功，请独立核对结果。超时后操作可能仍在继续，请勿直接重发。若提示已有草稿，请先在官方浮窗处理它。

## 移除

运行 `codex mcp remove skydive-windows`，如安装了 Skill，再移除对应的 Skill 目录。

工具接口设计参考 [MiniSkydive](https://github.com/MiG-NJU/MiniSkydive/tree/main/plugin/skydive-computer-use)。本项目不分发 Skydive 客户端或账号凭据。

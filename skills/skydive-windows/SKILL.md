---
name: skydive-windows
description: 当用户要求用官方 Skydive 操作 Windows 桌面、让 Codex 委托 Skydive 执行任务时使用。普通桌面操作不默认启动屏幕共享。
---

# Windows 官方 Skydive

使用已注册的 skydive-windows MCP 工具 computer_delegate，传入单行 goal。写明目标窗口、用户授权的动作、可观察的完成条件和停止边界。避免在参数里写密码、令牌或敏感内容，参数会出现在本机进程命令行。

提交会共享屏幕、占用前台并使用 Skydive 额度。若出现 SkydiveInput.exe 的 UAC 提示由用户处理。遇到登录、权限、对外发送或需要进一步授权的操作，先停止并交还用户。不要让两个桌面操控工具同时操作。

返回值只说明 Stop 控件的状态。通过目标应用、文件、日志或用户可见结果独立核验。任务可能仍在运行时，等待结果或请用户点击官方 Stop。超时或回执不明确时先核查，避免重复提交。存在草稿时保留原文。

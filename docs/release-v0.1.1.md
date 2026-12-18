MellowCursor v0.1.1 adds optional sign-in startup and persistent theme recovery.

- 新增“登录自启动”开关：使用当前用户启动项，不需要管理员权限。
- 新增“持续保持”开关：检测系统光标被重置后自动重应用主题。
- 异常退出后尝试重启程序；一分钟最多三次，防止重复启动循环。
- 主动选择“退出并恢复”或按 Ctrl + Alt + F12 时，保持退出。
- 保留原生光标跟随，后台每两秒检查一次，不逐帧绘制。

已验证：整体光标方案重置、单个文字光标重置、异常结束进程后的重启，以及主动退出后的恢复与不重启。

Extract the complete ZIP, run MellowCursor.exe, and enable Start with Windows and Keep applied in Settings if desired. Auto-start remains opt-in for downloaded copies.

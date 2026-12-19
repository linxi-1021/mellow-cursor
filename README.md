<div align="center">
  <img src="docs/mellow.png" width="88" alt="MellowCursor icon">
  <h1>MellowCursor · 柔光指针</h1>
  <p>Soft colors. Native motion.</p>
  <p>适用于 Windows 的多配色原生动态光标。柔和白边、统一投影、清晰的状态造型。</p>
  <a href="https://github.com/linxi-1021/mellow-cursor/releases/latest">下载 Windows 便携版</a>
</div>

![Eight color palettes](docs/palettes.png)

## 演示视频

[![MellowCursor Windows 实机操作录屏](docs/desktop-demo.gif)](https://github.com/linxi-1021/mellow-cursor/blob/main/docs/desktop-demo.mp4)

[▶ 观看 / 下载 Windows 实机操作录屏（MP4，720p，约 1 分钟）](docs/desktop-demo.mp4)

在 Windows 桌面的原生交互测试窗口中实录，逐一触发全部 13 种系统光标，包含实际文字选择、按钮按压与释放、8 套配色和三档大小切换。录屏直接捕获桌面与系统光标；测试窗口只提供控件和状态触发区域，不绘制光标图片。

视频录制于早期版本；v0.1.3 加厚白色描边、略微收小箭头内芯，并减淡投影。当前外观见下方状态图。

## 使用

1. 从 [Releases](https://github.com/linxi-1021/mellow-cursor/releases) 下载 `MellowCursor-v0.1.4-Windows.zip`。
2. **完整解压**，双击 `MellowCursor.exe`，选择配色即可。
3. 关闭设置窗口后继续在托盘运行；双击托盘图标可重新打开设置。
4. 按 **Ctrl + Alt + F12**，或选择托盘菜单中的“退出并恢复”，恢复 Windows 原有光标方案。
5. 想持续保持时，勾选 **Start with Windows / 登录自启动** 和 **Keep applied / 持续保持**。前者在登录 Windows 后静默启动；后者检测系统光标重置并自动重应用，异常退出时尝试重启程序。主动退出仍会恢复原方案，并在当前登录会话内保持退出；若自启动仍开启，下次登录会再次启动。

若 Windows 拒绝写入当前用户的启动文件夹，自启动不会启用，主题仍可继续运行；需要有权限的账户创建启动快捷方式。

运行要求：Windows 10/11、.NET Framework 4.8。便携包无需 Python、无需管理员权限，不发送网络请求。登录自启动默认不写入，需要通过设置或命令行启用。

## Windows 助手静态箭头（候选）

v0.1.4 可在设置中勾选 **Windows assistant / Windows 助手（静态候选）**，或运行 `MellowCursor.exe --assistant --quiet`，使用基于本机 Windows 参考截图拟合的黑色圆角箭头、浅色描边和紧凑阴影。

![Windows assistant static candidate](docs/assistant-candidate.png)

此模式将 13 个系统角色统一为同一静态箭头，文字、链接上也保持箭头，不播放停留或点击动画。它不再用 I 形、小手、等待环或方向箭头表达对应状态；未采集角色的统一映射是产品设置，不是已验证的助手状态行为。选回任一配色即可恢复原有状态造型和动画。

这是候选复刻，**并未确认与助手完全一致**：v4 在限定 8-bit 合成模型下黑白拟合零差异，中灰拟合仍有 36 个像素相差 1 灰度级；中灰已参与优化。原始物理尺寸、原生热点、透明度及完整状态仍未完全验证。默认大小按采集信息估算，三档原生画布为 76/92/112 像素；源热点为 64×64 截图画布中的估计点 (25,24)，随原生加载尺寸缩放。详细来源和限制见 [资源说明](assets/assistant/README.md)。

上方实录视频展示的是原配色模式，不是新助手模式。仓库不包含用户的完整桌面截图、点击日志或录屏。

## 功能

- **8 种配色**：玫瑰粉、薰衣草、海洋蓝、薄荷绿、蜜桃橙、日光黄、珊瑚红、石墨灰。
- **自定义颜色**：通过系统颜色选择器生成自己的整套光标。
- **13 种系统状态**：普通、文字输入、小手、等待、后台处理中、精确选择、候选选择、四个方向的缩放、移动、禁止操作。
- **动作反馈**：箭头停留摆动、箭头和小手的按压与释放反馈，可独立关闭。
- **三档大小**：小、中、大；热点随尺寸缩放。
- **统一视觉**：所有状态共用更清晰的白色描边、轻柔投影与低强度彩色光晕。
- **接管兼容**：托盘菜单可手动隐藏/恢复系统指针，避免与代理软件光标叠加。实验性的自动隐藏默认关闭；它仅检测 `cua_node` 服务进程，空闲服务也可能被误判为接管中，隐藏开关只在当前运行期间生效。
- **原生跟随**：Windows 更新鼠标位置和播放 ANI；没有透明置顶窗口，没有逐帧软件叠层，也没有鼠标低级钩子。
- **退出恢复**：运行期间临时替换系统光标，独立守护进程在主程序异常退出后尝试恢复。
- **持续保持**：每两秒核对原生光标指纹，检测到系统重置后重应用；异常退出可自动重启，连续一分钟最多尝试三次。主动退出不会被重新拉起。

![Cursor states](docs/states.png)

## 命令行

```powershell
.\MellowCursor.exe --theme lavender
.\MellowCursor.exe --assistant --quiet
.\MellowCursor.exe --theme mint --size large
.\MellowCursor.exe --color "#45aabb"
.\MellowCursor.exe --no-idle --no-click
.\MellowCursor.exe --quiet
.\MellowCursor.exe --quiet --autostart --keep-running
.\MellowCursor.exe --no-autostart
.\MellowCursor.exe --no-recovery
.\MellowCursor.exe --stop
.\MellowCursor.exe --validate
```

配色名称：`rose`, `lavender`, `ocean`, `mint`, `peach`, `sunshine`, `coral`, `graphite`。程序运行时再次传入选项，会更新现有实例。

`--assistant` 启用静态助手候选；`--theme` 或 `--color` 会退出助手模式。登录自启动会读取上次保存的模式。

设置与自定义配色缓存保存在 `%LOCALAPPDATA%\MellowCursor`，不会修改系统注册表中的光标方案。运行时 `--validate` 只验证资源加载，不应用光标。特殊应用自行绘制的光标可能不使用这些系统角色。Windows 安全桌面、独占全屏和远程桌面未验证。

## 从源码构建

需要 Windows、Python 3.10+、Pillow，以及 Windows 自带的 .NET Framework C# 编译器。

```powershell
python -m pip install -r requirements-dev.txt
.\build.ps1
python tests\verify_assets.py
.\package.ps1
```

已有资源时可用 `build.ps1 -SkipAssets` 仅编译应用。输出分别位于 `build/MellowCursor` 与 `dist`。

实录工具位于 `tools/DesktopDemo.cs` 和 `tools/record_desktop_demo.py`，使用 FFmpeg Desktop Duplication 捕获测试窗口区域。测试会实际移动和点击鼠标，结束后恢复玫瑰粉中号。早期资源动画生成器保留在 `tools/render_demo.py`，README 默认展示实机录屏。

`tests/runtime_smoke.py --exe <path> --apply` 会临时应用光标并验证配色、尺寸、正常退出与异常恢复；请先退出其他鼠标主题程序。常规资源测试与 CI 不应用鼠标设置。

`tests/persistence_smoke.py --exe <path> --apply` 验证系统整体重置、单个文本光标重置后的自动恢复，以及异常重启和主动退出。开启自启动在当前用户的 Windows“启动”文件夹创建 `MellowCursor.lnk`，可在设置中取消，不需要写入注册表启动项。

`tests/verify_blank.ps1 -Exe <path>` 在亮色和暗色背景上实际绘制隐藏光标，验证它不会改变背景像素；不会修改系统光标设置。

## 实现

Python/Pillow 根据仓库内的矢量路径生成 CUR/ANI。C# 托盘程序使用 `LoadImage` 和 `SetSystemCursor` 应用 13 个系统角色，仅在交互状态变化时更换资源。停留动画文件以 60 帧/秒制作；实际显示由 Windows 和显示设备决定。

图形源文件、资源编码和运行时代码均包含在仓库中，构建不依赖截图素材、其他应用的安装包或私有组件。此项目是独立的 Windows 光标主题，视觉灵感来自柔和的代理指针，不属于 OpenAI 官方项目。

## English

MellowCursor is a portable Windows cursor theme with eight palettes, custom colors, three sizes, distinct interaction states and optional native animations. Extract the release ZIP and run `MellowCursor.exe`. Close the settings window to keep it in the tray; press **Ctrl+Alt+F12** to exit and restore your registered cursor scheme. No Python is required at runtime. Build tools and verification scripts are included.

## License

[MIT](LICENSE).

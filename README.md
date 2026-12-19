<div align="center">
  <img src="docs/mellow.png" width="88" alt="MellowCursor 图标">
  <h1>MellowCursor · 柔光指针</h1>
  <p><em>Soft colors. Native motion.</em> · 柔和配色，原生跟随。</p>

  <p>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-5e5e5e" alt="License: MIT"></a>
    <a href="https://github.com/linxi-1021/mellow-cursor/releases/latest"><img src="https://img.shields.io/github/v/release/linxi-1021/mellow-cursor?label=Release&color=dd52a8" alt="Latest release"></a>
    <img src="https://img.shields.io/badge/.NET_Framework-4.8-512BD4" alt=".NET Framework 4.8">
    <img src="https://img.shields.io/badge/Windows-10%2F11-0078D6" alt="Windows 10/11">
  </p>

  <p><strong>一款适用于 Windows 的多配色原生动态光标主题。</strong><br>
  统一的白边描边、轻柔投影与低强度光晕，配合清晰的 13 种状态造型与按压反馈。</p>

  <a href="https://github.com/linxi-1021/mellow-cursor/releases/latest"><strong>下载 Windows 便携版</strong></a>
</div>

---

## 预览

### 全配色 × 全状态

8 套配色 × 13 种系统光标一览：每一列是一套配色的完整状态，每一行对比同一种状态在 8 种颜色下的样子（随系统主题自动切换明暗）。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/matrix-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/matrix.png">
  <img alt="MellowCursor 8 套配色 × 13 种状态一览" src="docs/matrix.png">
</picture>

![八套配色](docs/palettes.png)

![13 种系统状态（玫瑰粉默认配色，放大细节）](docs/states.png)

### 实机演示

[![MellowCursor Windows 实机操作演示](docs/desktop-demo.gif)](docs/desktop-demo.mp4)

[▶ 观看 / 下载完整演示（MP4，720p，约 1 分钟）](docs/desktop-demo.mp4)

演示在 Windows 桌面的原生交互测试窗口中实录，依次触发全部 13 种系统光标，包含实际文字选择、按钮按压与释放、8 套配色与三档大小切换。录屏直接捕获桌面与系统光标；测试窗口只提供控件和状态触发区域，不自行绘制光标图片。

---

## 特性

- **8 套配色**：玫瑰粉、薰衣草、海洋蓝、薄荷绿、蜜桃橙、日光黄、珊瑚红、石墨灰。
- **自定义颜色**：通过系统取色器生成属于你自己的整套光标。
- **13 种系统状态**：普通、文字输入、链接 / 手型、等待、后台处理、精确选择、候选选择、四向缩放、移动、禁止操作。
- **点击反馈**：箭头与手型的按压缩放和点击波纹，可在设置中独立开关。
- **三档大小**：小 / 中 / 大，热点随尺寸同步缩放。
- **统一视觉**：所有状态共享更清晰的白边描边、轻柔投影与低强度彩色光晕。
- **原生跟随**：由 Windows 更新鼠标位置并播放动画；无透明置顶窗口、无逐帧软件叠层、无低级鼠标钩子。
- **持续保持**：每两秒核对原生光标指纹，检测到系统重置后自动重应用；主程序异常退出时由守护进程自动重启（每分钟最多三次）。
- **登录自启动**：在当前用户「启动」文件夹创建快捷方式，登录后静默运行。
- **退出恢复**：按 **Ctrl + Alt + F12** 或选择托盘菜单「退出并恢复」，还原 Windows 原有光标方案。

---

## 快速开始

1. 从 [Releases](https://github.com/linxi-1021/mellow-cursor/releases/latest) 下载 `MellowCursor-v*-Windows.zip`。
2. **完整解压**到任意目录，双击 `MellowCursor.exe`，选择配色即可。
3. 关闭设置窗口后程序驻留托盘；双击托盘图标可重新打开设置。
4. 按 **Ctrl + Alt + F12**，或托盘菜单「退出并恢复」，还原系统光标。

**运行要求**：Windows 10 / 11，.NET Framework 4.8。便携包无需 Python、无需管理员权限，也不发送网络请求。

### 开机自启与持久保持

- **Start with Windows / 登录自启动**：登录后静默启动。
- **Keep applied / 持续保持**：检测系统光标被重置后自动重应用，异常退出时自动重启。

主动退出仍会恢复原方案，并在当前登录会话内保持退出；若自启动仍开启，下次登录会再次启动。若 Windows 拒绝写入启动文件夹，自启动不会启用，但主题仍可正常运行。

---

## 命令行

| 选项 | 说明 |
| --- | --- |
| `--theme <名称>` | 选择配色：`rose` `lavender` `ocean` `mint` `peach` `sunshine` `coral` `graphite` |
| `--color <#rrggbb>` | 使用自定义颜色生成整套光标 |
| `--size <small\|medium\|large>` | 设置光标大小 |
| `--no-click` | 关闭点击反馈 |
| `--keep-running` / `--no-recovery` | 开启 / 关闭「持续保持」 |
| `--autostart` / `--no-autostart` | 开启 / 关闭登录自启动 |
| `--quiet` | 静默启动（不打开设置窗口） |
| `--assistant` | 启用实验性的静态助手候选（见下文） |
| `--stop` | 退出并恢复系统光标 |
| `--validate` | 仅校验资源加载，不应用光标 |

```powershell
.\MellowCursor.exe --theme lavender
.\MellowCursor.exe --theme mint --size large
.\MellowCursor.exe --color "#45aabb"
.\MellowCursor.exe --quiet --autostart --keep-running
.\MellowCursor.exe --stop
```

程序运行时再次传入选项，会更新现有实例；`--theme` 或 `--color` 会退出助手模式。登录自启动会读取上次保存的模式。

设置与自定义配色缓存保存在 `%LOCALAPPDATA%\MellowCursor`，不修改系统注册表中的光标方案。

---

## 实验性功能

### Windows 助手静态候选

在设置中勾选 **Windows assistant / Windows 助手（静态候选）**，或运行 `MellowCursor.exe --assistant --quiet`，可将 13 个系统角色统一为同一黑色圆角静态箭头（浅色描边 + 紧凑阴影）。

![Windows 助手静态候选](docs/assistant-candidate.png)

该模式统一为静态箭头，不播放点击动画，也不以 I 形、手型、等待环等造型区分状态。选回任一配色即可恢复原有状态造型与动画。此候选为估计值，原始物理尺寸、原生热点与完整状态尚未完全验证；详细来源与限制见 [资源说明](assets/assistant/README.md)。

### 屏幕接管时自动隐藏

托盘菜单可手动「立即隐藏指针」，或开启「屏幕接管时自动隐藏」。后者检测 `cua_node` 服务进程，避免与代理软件的指针叠加。该检测为实验性，空闲服务也可能被误判；隐藏开关仅在当前运行期间生效。

---

## 从源码构建

需要 Windows、Python 3.10+、Pillow，以及 Windows 自带的 .NET Framework C# 编译器（`csc.exe`）。

```powershell
python -m pip install -r requirements-dev.txt
.\build.ps1
python tests\verify_assets.py
.\package.ps1
```

已有资源时可用 `.\build.ps1 -SkipAssets` 仅编译应用。输出分别位于 `build\MellowCursor` 与 `dist`。

### 测试

- `tests/verify_assets.py` — 校验全部资源可加载。
- `tests/runtime_smoke.py --exe <路径> --apply` — 临时应用光标并验证配色、尺寸、正常退出与异常恢复（需先退出其他鼠标主题程序）。
- `tests/persistence_smoke.py --exe <路径> --apply` — 验证系统重置后的自动恢复、异常重启与主动退出。
- `tests/verify_blank.ps1 -Exe <路径>` — 在亮暗背景上绘制隐藏光标，验证不改变背景像素。

常规资源测试与 CI 不会应用鼠标设置。

---

## 工作原理

Python / Pillow 根据仓库内的矢量轮廓生成 CUR / ANI 光标资源；C# 托盘程序通过 `LoadImage` 与 `SetSystemCursor` 替换 13 个系统角色，仅在交互状态变化时更换资源。资源文件、图形源与运行时代码均包含在本仓库中，构建不依赖截图素材、其他应用的安装包或私有组件。

MellowCursor 是一款独立的 Windows 光标主题，不属于任何第三方官方项目。

---

## License

[MIT](LICENSE)

---

## English

MellowCursor is a portable Windows cursor theme with eight palettes, custom colors, three sizes, distinct interaction states and optional click feedback. Extract the release ZIP and run `MellowCursor.exe`. Close the settings window to keep it in the tray; press **Ctrl+Alt+F12** to exit and restore your registered cursor scheme. No Python is required at runtime — only Windows 10/11 and .NET Framework 4.8. Build tools and verification scripts are included.

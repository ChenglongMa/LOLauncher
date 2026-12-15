<p align="center">
    <img src="./docs/icon.png" alt="LOLauncher logo" width="320px">
</p>

<div align="center">

![Windows Version](https://img.shields.io/badge/WinOS_Version-10%2B-green?logo=windows)
[![GitHub License](https://img.shields.io/github/license/ChenglongMa/LOLauncher)](https://github.com/ChenglongMa/LOLauncher/blob/main/LICENSE)

</div>

# 英雄联盟，一键喊话！

本仓库是 LOLauncher 的**精简版本**，只保留 **一键喊话** 功能。

以下功能已经移除：

- 修改英雄联盟 / 云顶之弈语言
- 启动 Riot Client / 游戏
- 自动更新检查
- 其他与一键喊话无关的设置项

## 功能

### 一键喊话

您可以设置一键喊话的**快捷键**以及**喊话内容**。

> [!IMPORTANT]
>
> 1. 请将游戏窗口模式设置为**无边框全屏**。
> 2. 使用`一键喊话`前请确保聊天框处于**关闭**状态。
> 3. 开启`一键喊话`后建议先开一局自定义或训练模式测试一下。
>
> 详细信息请参考 [一键喊话功能的注意事项](./docs/notes_on_quick_chat.md)。

## 安装并运行

1. 前往 [Release 页面](https://github.com/ChenglongMa/LOLauncher/releases/latest) 下载最新版本的 `LOLauncher.zip`。
2. 解压缩 `LOLauncher.zip` 到任意目录。
3. 运行 `LOLauncher.exe`。

> [!NOTE]
> 发布页面中的旧版本可能仍包含完整功能。如需只使用一键喊话，请使用本仓库重新构建的版本。

## 使用说明

1. 运行 `LOLauncher.exe`，主窗口只显示“一键喊话设置”。
2. 打开“一键喊话”开关，并选择快捷键。
3. 点击“设置喊话内容”，编辑 `quick_chat.txt`，一行一条消息，以 `#` 开头的行会被忽略。
4. 启动英雄联盟并进入对局，确保聊天框处于关闭状态。
5. 按下快捷键显示喊话列表，点击其中一条即可发送。

关闭主窗口会最小化到系统托盘；可以通过托盘菜单显示窗口、开关一键喊话或完全退出。

## 配置文件

首次运行后会在 `C:\Users\<你的用户名>\.lolauncher` 下生成：

- `config.json`：仅保存一键喊话相关的配置。
- `quick_chat.txt`：喊话内容，一行一条。
- `gui_config.json`：窗口位置、尺寸和主题。

## 开发与构建

本项目使用 [uv](https://docs.astral.sh/uv/) 管理 Python 依赖，并限制使用 Python 3.11。

```powershell
uv python install 3.11
uv sync
uv run python src/main.py
```

构建发布包（需要在 Windows 上执行）：

```powershell
.\build.ps1
```

构建调试版本：

```powershell
.\build.ps1 -Dev
```

也可以在 GitHub 仓库的 **Actions → Build Windows package** 中手动运行工作流，下载构建好的 `LOLauncher.zip`。

## 声明

本程序只用于通过游戏聊天框发送预先配置的文本，不修改游戏文件，也不影响游戏机制。请遵守游戏服务条款，文明游戏。

## 许可

本项目基于原 LOLauncher 项目修改，遵循 [GPL-3.0](./LICENSE) 许可证。

原作者：Chenglong Ma（[GitHub](https://github.com/ChenglongMa/LOLauncher)）

# llm2word 0.2.3

Windows x64 clipboard history and native Word equation insertion.

## 0.2.3

偏好设置 → 界面语言。可在简体中文和 English 之间即时切换，选择保存在本机 appearance.ini。界面、托盘和应用内提示会更新，剪贴板内容、外部程序标题和 Windows 系统界面保持原样。升级 0.2.x 时，从托盘退出后替换 main.py 即可。

Choose Preferences → Language to switch between Simplified Chinese and English. Your choice is saved automatically. This version requires Windows. It uses Win32 clipboard and hotkey APIs, DPAPI, and Microsoft Word COM automation. There is no macOS application in this package.

## 0.2.2

偏好设置 → 外观主题。点击或拖动滑块选择浅色、深色或跟随系统，支持左右方向键。默认保持浅色。跟随系统依据 Windows 应用模式更新。主题偏好单独保存在 %LOCALAPPDATA%\llm2word\appearance.ini。下拉选项仅显示一层圆角高亮。升级时先右键托盘退出程序，0.2.0 或 0.2.1 用户只需替换 main.py。

## 0.2.1

统一浅色界面。修复深色系统下筛选和容量下拉列表、菜单及弹窗的文字对比度。可退出 0.2.0 后单独替换 main.py，保留原有历史和设置。

## Windows 便携版

解压 Windows 压缩包到本地可写目录。完整保留 runtime 文件夹和旁边的文件，双击 llm2word.exe。首次显示主窗口，之后默认显示在通知区域（可能在 ∧ 中）。再运行一次可唤出窗口。不要同时运行 v0.1。

- 公式直贴无需开启记录。用记事本打开 example.txt，全选复制，在空白桌面版 Word 正文中单击，按 Ctrl + Alt + Shift + V。预计得到 5 个可编辑公式。平时优先用 ChatGPT 回答末尾的复制按钮。
- 开启记录后，复制文本，在目标输入框按 Ctrl + Alt + H，核对目标标题后单击记录。公式默认插入桌面 Word，其他程序可从更多菜单选择纯文本。纯文本粘贴会改写系统剪贴板，支持接受 Ctrl+V 的常规窗口。若目标程序以管理员权限运行，自动粘贴可能受限。
- 支持搜索、分类、删除、清空。偏好设置可选 10 / 25 / 50 / 100 / 200 / 500 条。按正文去重，最新在前。正文与公式 HTML 累计最多 12 MiB，超出淘汰最早记录。单条正文最多 12 万字符，公式 HTML 小于 1.5 MB。仅处理文字及相关公式标记，不保存图片和文件。快速连续复制可能漏记。
- 标题栏可最小化、最大化，拖动边框缩放。关闭隐藏到托盘，右键托盘可退出。未设置开机自启。
- 首次默认关闭记录。开启后设置跨重启保留，后台约每 160 毫秒检查剪贴板序号，遇到常见排除标志会跳过。仍可能保存密码、验证码、复制片段的 HTML 上下文。复制敏感信息前请暂停。历史保存在 %LOCALAPPDATA%\\llm2word 下，通过当前 Windows 用户的 DPAPI 加密。同一账户下程序可能读取数据。清空只影响本软件，不影响 Windows 剪贴板或其他软件。退出后删除该数据目录可重置。
- 转换在本机运行，临时 DOCX 正常退出转换时清理。复杂宏、丢失标记的公式或选择性复制可能解析失败。请核对原文，先用空白文档试用。仅支持 Word 桌面版正文，保持单个 Word 实例。此版本未签名，尚未在 Windows 和 Word 上实机验证。

## Source

Windows 11 x64, Python 3.12 x64. Install requirements in a virtual environment, run python test.py, then pythonw main.py. To build the GUI launcher from this directory with Zig 0.13:

    zig cc -target x86_64-windows-gnu -Os -s -Wl,--subsystem,windows launcher.c icon.rc -luser32 -o llm2word.exe

The launcher expects the embeddable Python 3.12 x64 distribution in runtime/ with requirements installed into that directory, runtime/python312._pth matching the supplied file, and pywin32_system32 DLLs copied to runtime/. Keep main.py, native.py, convert.py and app.ico beside the launcher. The launcher alone is not a complete release.

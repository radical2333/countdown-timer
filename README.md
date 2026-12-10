# 倒计时提醒器

一个 Linux 桌面倒计时工具，支持自定义时间与提醒文字、暂停/继续、重置，以及到点弹窗和提示音。托盘可用时可以在后台运行；不可用时仍可正常计时。

## 安装与使用

需要 Linux 图形桌面、Python 3.8+ 和 Tk。下载安装包：[GitHub Releases](https://github.com/radical2333/countdown-timer/releases/latest)。解压后，在解压目录运行：

```bash
sudo bash install.sh
countdown-timer
```

也可以在应用菜单打开「倒计时提醒器」。输入时长，按「开始」即可。在 Wayland 下，Tk 需要桌面提供 XWayland；托盘显示取决于桌面和托盘后端。

## 卸载

在解压目录运行 `sudo bash uninstall.sh`。卸载会移除应用、启动器和菜单项，不会卸载共享系统依赖，也不会扫描用户目录。

## 源码

```bash
git clone https://github.com/radical2333/countdown-timer.git
cd countdown-timer
python3 countdown_timer.py
```

直接运行需要系统已安装 Tk；托盘依赖可在虚拟环境中用 `python -m pip install -r requirements.txt` 安装。详见 [安装说明](INSTALL.txt)。

[Radical_3](https://github.com/radical2333) · [MIT 许可证](LICENSE)

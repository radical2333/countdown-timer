#!/bin/bash
set -euo pipefail

if (( EUID != 0 )); then
    echo "请运行：sudo bash install.sh" >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR=/opt/countdown-timer
for file in countdown_timer.py icon.png launcher.sh countdown-timer.desktop requirements.txt; do
    if [[ ! -f "$SCRIPT_DIR/$file" ]]; then
        echo "安装包缺少文件：$file" >&2
        exit 1
    fi
done

if [[ -L "$APP_DIR" || -L "$APP_DIR/venv" ]]; then
    echo "安装目录或虚拟环境是符号链接，已停止。" >&2
    exit 1
fi

if command -v apt-get >/dev/null; then
    apt-get update
    apt-get install -y python3 python3-venv python3-tk desktop-file-utils
elif command -v dnf >/dev/null; then
    dnf install -y python3 python3-pip python3-tkinter desktop-file-utils
elif command -v yum >/dev/null; then
    yum install -y python3 python3-pip python3-tkinter desktop-file-utils
elif command -v pacman >/dev/null; then
    pacman -S --needed --noconfirm python python-pip tk desktop-file-utils
fi

python3 -c 'import sys, tkinter; sys.exit(0 if sys.version_info >= (3, 8) else "需要 Python 3.8 或更新版本")'
install -d -m 0755 "$APP_DIR"
python3 -m venv --system-site-packages "$APP_DIR/venv"

# 托盘只是可选功能；下载失败时主程序仍然能安装使用。
if ! "$APP_DIR/venv/bin/python3" -m pip install --disable-pip-version-check --no-input -r "$SCRIPT_DIR/requirements.txt"; then
    echo "未能安装可选托盘依赖；倒计时可在主窗口运行。" >&2
fi
"$APP_DIR/venv/bin/python3" -c 'import tkinter'

install -m 0755 "$SCRIPT_DIR/countdown_timer.py" "$APP_DIR/countdown_timer.py"
install -m 0644 "$SCRIPT_DIR/icon.png" "$APP_DIR/icon.png"
install -D -m 0755 "$SCRIPT_DIR/launcher.sh" /usr/local/bin/countdown-timer
install -D -m 0644 "$SCRIPT_DIR/countdown-timer.desktop" /usr/share/applications/countdown-timer.desktop

if command -v update-desktop-database >/dev/null; then
    update-desktop-database /usr/share/applications || echo "菜单缓存未刷新，请重新登录。" >&2
fi

echo "安装完成。请以普通用户运行 countdown-timer，或在应用菜单打开「倒计时提醒器」。"

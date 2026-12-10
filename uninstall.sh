#!/bin/bash
# 只移除安装脚本创建的系统路径，不扫描用户主目录。
set -euo pipefail

if (( EUID != 0 )); then
    echo "请运行：sudo bash uninstall.sh" >&2
    exit 1
fi

read -r -p "确定卸载倒计时提醒器？ (y/N): " confirm || exit 0
if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
    echo "已取消卸载"
    exit 0
fi

rm -f -- /usr/local/bin/countdown-timer /usr/share/applications/countdown-timer.desktop
rm -rf -- /opt/countdown-timer
if command -v update-desktop-database >/dev/null; then
    update-desktop-database /usr/share/applications || echo "菜单缓存未刷新，请重新登录。" >&2
fi
echo "已卸载倒计时提醒器；系统依赖和用户文件未改动。"

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从环境变量生成 notify_config.json（GitHub Actions / CI 场景专用）。

环境变量（任一为空即跳过该通道）：
  WECOM_WEBHOOK / PUSHPLUS_TOKEN / BARK_URL / SERVERCHAN_SENDKEY / SUCCESS_NOTIFY

用法：python gen_notify_config.py <输出路径>
行为：未配置任何通道 → 不生成文件（退出码 0）；已配置 → 写入文件并打印已启用通道名（绝不打印密钥）
"""

import json
import os
import sys


def _truthy(v):
    return str(v or "").strip().lower() in ("1", "true", "yes", "on", "y")


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("用法: python gen_notify_config.py <输出路径>\n")
        sys.exit(2)

    out_path = sys.argv[1]

    wecom = (os.environ.get("WECOM_WEBHOOK") or "").strip()
    pushplus = (os.environ.get("PUSHPLUS_TOKEN") or "").strip()
    bark = (os.environ.get("BARK_URL") or "").strip()
    serverchan = (os.environ.get("SERVERCHAN_SENDKEY") or "").strip()
    success_notify = _truthy(os.environ.get("SUCCESS_NOTIFY"))

    channels = []
    if wecom:
        channels.append("wecom_webhook")
    if pushplus:
        channels.append("pushplus_token")
    if bark:
        channels.append("bark_url")
    if serverchan:
        channels.append("serverchan_sendkey")

    if not channels:
        print("未配置任何通知通道，跳过推送配置生成。")
        sys.exit(0)

    cfg = {"enabled": True, "success_notify": success_notify}
    if wecom:
        cfg["wecom_webhook"] = wecom
    if pushplus:
        cfg["pushplus_token"] = pushplus
    if bark:
        cfg["bark_url"] = bark
    if serverchan:
        cfg["serverchan_sendkey"] = serverchan

    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    print("已生成推送配置：%s" % out_path)
    print("已启用通道：%s" % ", ".join(channels))
    print("成功播报：%s" % ("开启" if success_notify else "关闭（仅失败时提醒）"))


if __name__ == "__main__":
    main()

"""
操作变更监控 Web 系统
读取 ~/Desktop/操作变更/ 下的变更记录，按日期展示
"""
import os
import re
from datetime import datetime
from flask import Flask, render_template, request, abort

app = Flask(__name__)

# 数据源根目录
DATA_ROOT = os.path.expanduser("~/Desktop/操作变更")

def get_all_dates():
    """获取所有日期文件夹，按最新日期排序"""
    if not os.path.isdir(DATA_ROOT):
        return []
    dates = []
    for name in os.listdir(DATA_ROOT):
        path = os.path.join(DATA_ROOT, name)
        if os.path.isdir(path) and re.match(r"^\d{4}-\d{2}-\d{2}$", name):
            dates.append(name)
    return sorted(dates, reverse=True)

def get_record_by_date(date_str):
    """读取指定日期的变更记录.md"""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        return None
    record_file = os.path.join(DATA_ROOT, date_str, "变更记录.md")
    if not os.path.isfile(record_file):
        return None
    with open(record_file, "r", encoding="utf-8") as f:
        return f.read()

def parse_record(content):
    """将Markdown内容解析为结构化数据"""
    if not content:
        return []

    entries = []
    # 按 ### 或 ## 分隔条目（忽略前头的标题）
    blocks = re.split(r"(?=^#{1,3}\s)", content, flags=re.MULTILINE)

    current = {}
    for block in blocks:
        block = block.strip()
        if not block:
            continue

        # 匹配一级标题（变更概述、自动化机制说明等，跳过）
        if re.match(r"^#\s+", block):
            continue

        # 匹配 ## 本次变更 或 ## 变更N 或 ### 📋 测试 等
        m = re.match(r"^#{2,3}\s+(.+?)$", block, re.MULTILINE)
        if m:
            # 保存上一个
            if current:
                entries.append(current)
            title = m.group(1).strip()
            current = {"title": title, "body": ""}
        elif current:
            current["body"] += block + "\n"

    if current:
        entries.append(current)

    return entries

@app.route("/")
def index():
    """首页：日期列表"""
    dates = get_all_dates()
    return render_template("index.html", dates=dates)

@app.route("/date/<date_str>")
def date_view(date_str):
    """按日期查看详细记录"""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        abort(404)

    content = get_record_by_date(date_str)
    if content is None:
        abort(404)

    entries = parse_record(content)
    dates = get_all_dates()
    return render_template("date.html", date_str=date_str, entries=entries, dates=dates)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

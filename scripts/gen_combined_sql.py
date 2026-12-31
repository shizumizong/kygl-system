#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并 sql/schema.sql 与 sql/seed.sql 生成一键导入脚本 sql/vueworkdb_teach.sql。"""
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"


def main():
    schema = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    seed = (SQL_DIR / "seed.sql").read_text(encoding="utf-8")
    # 去掉 seed.sql 开头重复的 SET NAMES / USE 语句
    seed_lines = []
    for line in seed.splitlines():
        stripped = line.strip()
        if stripped.upper() in ("SET NAMES UTF8MB4;", "USE `VUEWORKDB_TEACH`;") and not seed_lines:
            continue
        seed_lines.append(line)
    header = (
        "-- =====================================================================\n"
        "-- 科研项目管理系统 数据库一键导入脚本（建表 + 基础数据 + 演示数据）\n"
        f"-- 由 scripts/gen_combined_sql.py 于 {datetime.now():%Y-%m-%d %H:%M:%S} 生成\n"
        "-- 适用：MySQL 8.0+，字符集 utf8mb4；可直接在 Navicat / mysql 客户端执行\n"
        "-- =====================================================================\n\n"
    )
    content = header + schema.rstrip() + "\n\n-- --------------------------- 基础与演示数据 ---------------------------\n\n" + "\n".join(seed_lines).lstrip() + "\n"
    out = SQL_DIR / "vueworkdb_teach.sql"
    out.write_text(content, encoding="utf-8")
    print(f"[OK] generated {out.relative_to(ROOT)} ({len(content)} chars)")


if __name__ == "__main__":
    main()

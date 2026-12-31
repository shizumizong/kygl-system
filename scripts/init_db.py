#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初始化 MySQL 数据库：执行 sql/schema.sql 与 sql/seed.sql。

用法：
    .venv/Scripts/python.exe scripts/init_db.py            # 重建表并导入基础/演示数据
    .venv/Scripts/python.exe scripts/init_db.py --no-seed  # 只建表
"""
import argparse
import sys
from pathlib import Path

import pymysql
from pymysql.constants import CLIENT

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend" / "src"
sys.path.insert(0, str(BACKEND_SRC))

from config import config  # noqa: E402


def run_sql_file(conn, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(sql)
        while cur.nextset():
            pass
    print(f"[OK] executed {path.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-seed", action="store_true", help="only create schema")
    args = parser.parse_args()

    mysql = config.mysql
    conn = pymysql.connect(
        host=mysql.host,
        port=mysql.port,
        user=mysql.username,
        password=mysql.password,
        charset="utf8mb4",
        autocommit=True,
        client_flag=CLIENT.MULTI_STATEMENTS,
    )
    try:
        run_sql_file(conn, ROOT / "sql" / "schema.sql")
        if not args.no_seed:
            run_sql_file(conn, ROOT / "sql" / "seed.sql")
        with conn.cursor() as cur:
            cur.execute(f"USE `{mysql.database}`")
            for table in [
                "sys_depts", "sys_roles", "sys_users", "sys_menus",
                "research_project", "research_paper", "log_opers",
            ]:
                cur.execute(f"SELECT COUNT(*) FROM `{table}`")
                print(f"  {table:18s} {cur.fetchone()[0]:>4d} rows")
    finally:
        conn.close()
    print(f"[DONE] database `{mysql.database}` is ready at {mysql.host}:{mysql.port}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动入口（与 flask-teach 教学项目保持一致）。

开发模式：python src/main.py 或 kygl-dev
生产模式：waitress 启动，kygl-prod
"""
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from logging import getLogger  # noqa: E402

from waitress import serve  # noqa: E402

from apps import get_app  # noqa: E402
from config import config, configure_logging  # noqa: E402

configure_logging(config.log.level)
logger = getLogger(__name__)


def entry_point():
    """生产模式：使用 waitress 启动 WSGI 服务"""
    serve(get_app(), host=config.app.host, port=config.app.port, threads=8)


def development_entry_point():
    """开发模式：Flask 内置服务器（关闭 reloader，便于调试）"""
    get_app().run(host=config.app.host, port=config.app.port, debug=config.app.debug, use_reloader=False)


if __name__ == "__main__":
    logger.warning("直接运行 main.py 仅适用于开发环境！生产环境请使用 kygl-prod 命令。")
    development_entry_point()

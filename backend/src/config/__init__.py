"""配置模块入口：导出 config 与日志初始化函数。"""
from config.config import config, BACKEND_DIR, SRC_DIR  # noqa: F401
from config.logging import configure_logging  # noqa: F401

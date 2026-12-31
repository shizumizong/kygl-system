"""apps/schemas/__init__.py：新增 *_vm.py 后在此 import（对应《python后台注意》第 1 条）"""
from apps.schemas.auth_vm import *  # noqa: F401,F403
from apps.schemas.project_vm import *  # noqa: F401,F403
from apps.schemas.paper_vm import *  # noqa: F401,F403

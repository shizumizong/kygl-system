"""ORM 模型汇总（新增业务表时在此登记，便于 metadata 统一建表）。"""
from db.models.base import Base  # noqa: F401
from db.models.sys_dept import SysDept  # noqa: F401
from db.models.sys_user import SysUser  # noqa: F401
from db.models.sys_role import SysRole, SysUserRole  # noqa: F401
from db.models.sys_menu import SysMenu, SysRoleMenu  # noqa: F401
from db.models.project import ResearchProject  # noqa: F401
from db.models.paper import ResearchPaper  # noqa: F401
from db.models.oper_log import OperLog  # noqa: F401

__all__ = [
    "Base",
    "SysDept",
    "SysUser",
    "SysRole",
    "SysUserRole",
    "SysMenu",
    "SysRoleMenu",
    "ResearchProject",
    "ResearchPaper",
    "OperLog",
]

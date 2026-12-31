"""认证服务：密码校验、用户信息、角色权限与菜单树。"""
import hashlib
from typing import Dict, List, Optional, Tuple

from werkzeug.security import check_password_hash

from apps.errors import ApiError
from db import Session, engine
from db.models.sys_menu import SysMenu
from db.models.sys_user import SysUser


def verify_password(stored_hash: Optional[str], raw_password: str) -> bool:
    """支持 werkzeug 哈希（scrypt/pbkdf2）以及模板数据库中的 32 位 MD5 密码。"""
    if not stored_hash:
        return False
    if len(stored_hash) == 32 and all(c in "0123456789abcdefABCDEF" for c in stored_hash):
        return hashlib.md5(raw_password.encode("utf-8")).hexdigest().upper() == stored_hash.upper()
    try:
        return check_password_hash(stored_hash, raw_password)
    except ValueError:
        return False


def hash_password(raw_password: str) -> str:
    from werkzeug.security import generate_password_hash

    return generate_password_hash(raw_password, method="pbkdf2:sha256")


class AuthService:
    @staticmethod
    def get_user_by_username(username: str) -> Optional[SysUser]:
        with Session(engine) as session:
            return session.query(SysUser).filter(SysUser.username == username).first()

    @staticmethod
    def authenticate(username: str, password: str) -> Tuple[dict, List[str], List[str], list]:
        """校验用户名密码，返回 (用户, 角色key列表, 权限标识列表, 菜单树)"""
        with Session(engine) as session:
            user = session.query(SysUser).filter(SysUser.username == username).first()
            if not user:
                raise ApiError(400, "用户名或密码错误")
            if user.status != "0":
                raise ApiError(403, "账号已被停用，请联系管理员")
            if not verify_password(user.password, password):
                raise ApiError(400, "用户名或密码错误")

            role_keys = [r.role_key for r in user.roles]
            is_admin = "admin" in role_keys

            if is_admin:
                menus = (
                    session.query(SysMenu)
                    .filter(SysMenu.status == "0")
                    .order_by(SysMenu.sort, SysMenu.menu_id)
                    .all()
                )
            else:
                menu_map = {}
                for role in user.roles:
                    for menu in role.menus:
                        if menu.status == "0":
                            menu_map[menu.menu_id] = menu
                menus = sorted(menu_map.values(), key=lambda m: (m.sort or 0, m.menu_id))

            permissions = sorted({m.permission.strip() for m in menus if m.permission})
            menu_tree = AuthService.build_menu_tree([m for m in menus if m.menu_type in ("M", "C")])

            # 触发关系加载后再返回
            user_dict = {
                "userId": user.user_id,
                "username": user.username,
                "nickName": user.nick_name or user.username,
                "deptId": user.dept_id,
                "deptName": user.dept.dept_name if user.dept else "",
                "email": user.email or "",
                "phone": user.phone or "",
                "avatar": "",
                "roleId": user.roles[0].role_id if user.roles else None,
                "roleKeys": role_keys,
                "roleNames": [r.role_name for r in user.roles],
            }
            return user_dict, role_keys, permissions, menu_tree

    @staticmethod
    def build_menu_tree(menus: List[SysMenu]) -> list:
        nodes = {
            m.menu_id: {
                "menuId": m.menu_id,
                "menuName": m.menu_name,
                "path": m.path or "",
                "component": m.component or "",
                "icon": m.icon or "",
                "permission": m.permission or "",
                "menuType": m.menu_type,
                "children": [],
            }
            for m in menus
        }
        roots = []
        for m in menus:
            node = nodes[m.menu_id]
            if m.parent_id and m.parent_id in nodes:
                nodes[m.parent_id]["children"].append(node)
            else:
                roots.append(node)
        return roots

    @staticmethod
    def get_permissions(user_id: int) -> Tuple[List[str], List[str]]:
        """按用户 ID 实时查询权限，用于 JWT 装饰器鉴权。"""
        with Session(engine) as session:
            user = session.query(SysUser).filter(SysUser.user_id == user_id).first()
            if not user:
                raise ApiError(401, "登录状态已失效，请重新登录")
            role_keys = [r.role_key for r in user.roles]
            if "admin" in role_keys:
                menus = session.query(SysMenu).filter(SysMenu.status == "0").all()
            else:
                menu_map = {}
                for role in user.roles:
                    for menu in role.menus:
                        if menu.status == "0":
                            menu_map[menu.menu_id] = menu
                menus = list(menu_map.values())
            perms = sorted({m.permission.strip() for m in menus if m.permission})
            return role_keys, perms

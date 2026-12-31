"""JWT 认证与权限装饰器（对应任务书“JWT + 装饰器”要求）。"""
from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Callable, Tuple

import jwt
from flask import g, request

from apps.errors import ApiError
from config import config
from db.services.auth_service import AuthService


def create_access_token(user_id: int, username: str, roles: list) -> Tuple[str, int]:
    """生成 JWT，返回 (token, 过期时间戳)"""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=config.jwt.expire_minutes)
    payload = {
        "sub": str(user_id),
        "username": username,
        "roles": roles,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    token = jwt.encode(payload, config.jwt.secret, algorithm=config.jwt.algorithm)
    return token, int(expire.timestamp())


def _extract_token() -> str:
    token = (request.headers.get("AUTH-TOKEN") or "").strip()
    if not token:
        auth = (request.headers.get("Authorization") or "").strip()
        if auth.lower().startswith("bearer "):
            token = auth[7:].strip()
    return token


def resolve_current_user() -> dict:
    """解析请求头中的 JWT 并加载用户权限，失败抛出 401。"""
    token = _extract_token()
    if not token:
        raise ApiError(401, "未登录或登录状态已失效，请重新登录")
    try:
        payload = jwt.decode(token, config.jwt.secret, algorithms=[config.jwt.algorithm])
    except jwt.ExpiredSignatureError:
        raise ApiError(401, "登录已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise ApiError(401, "无效的登录凭证，请重新登录")

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise ApiError(401, "无效的登录凭证，请重新登录")

    role_keys, permissions = AuthService.get_permissions(user_id)
    return {
        "userId": user_id,
        "username": payload.get("username") or "",
        "roles": role_keys,
        "permissions": permissions,
    }


def jwt_required(fn: Callable) -> Callable:
    """校验 JWT 并将当前用户放入 flask.g.current_user"""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        g.current_user = resolve_current_user()
        return fn(*args, **kwargs)

    return wrapper


def require_perm(*required: str) -> Callable:
    """JWT + 权限标识校验（admin 角色放行全部权限）"""

    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            g.current_user = resolve_current_user()
            current = g.current_user
            if "admin" not in current["roles"]:
                missing = [p for p in required if p not in current["permissions"]]
                if missing:
                    raise ApiError(403, "权限不足，无法执行该操作")
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def current_username() -> str:
    return getattr(g, "current_user", {}).get("username", "anonymous")


def client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "127.0.0.1"

"""认证接口：登录、退出、当前用户信息。"""
from flask import g, request

from apps import DDetBlueprint
from apps.auth import client_ip, create_access_token, current_username, jwt_required
from apps.schemas.auth_vm import LoginRequest
from apps.schemas.common import CommonResponse
from db.services.auth_service import AuthService
from db.services.log_service import LogService

auth_bp = DDetBlueprint("auth", __name__, url_prefix="/api/v1/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    req = LoginRequest.model_validate(data)
    user, roles, permissions, menus = AuthService.authenticate(req.username, req.password)
    token, expire_at = create_access_token(user["userId"], user["username"], roles)

    LogService.write(
        title="用户登录",
        business_type=4,
        method="POST",
        oper_name=user["username"],
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=f"用户 {user['username']} 登录系统",
    )
    return CommonResponse.success(
        data={
            "token": token,
            "expire": expire_at,
            "user": user,
            "roles": roles,
            "permissions": permissions,
            "menus": menus,
        },
        message="登录成功",
    )


@auth_bp.route("/logout", methods=["POST"])
@jwt_required
def logout():
    LogService.write(
        title="退出登录",
        business_type=6,
        method="POST",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param="用户退出登录",
    )
    return CommonResponse.success(message="已退出登录")


@auth_bp.route("/profile", methods=["GET"])
@jwt_required
def profile():
    current = g.current_user
    from db import Session, engine
    from db.models.sys_user import SysUser

    with Session(engine) as session:
        user = session.query(SysUser).filter(SysUser.user_id == current["userId"]).first()
        data = {
            "userId": current["userId"],
            "username": current["username"],
            "nickName": user.nick_name if user else current["username"],
            "deptName": user.dept.dept_name if user and user.dept else "",
            "roles": current["roles"],
            "permissions": current["permissions"],
        }
    return CommonResponse.success(data)

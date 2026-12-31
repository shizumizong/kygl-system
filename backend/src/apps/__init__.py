"""
Flask 应用初始化（对应 flask-teach 的 apps/__init__.py）。

应用实例、错误处理器与 DDetBlueprint 自动登记机制沿用模板写法；
新增路由模块后需在本文件末尾 import，以便 get_app() 时注册蓝图。
"""
import logging

import werkzeug.serving
from flask import Blueprint, Flask
from flask_cors import CORS
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import HTTPException

from apps.errors import ApiError
from apps.schemas.common import CommonResponse

werkzeug.serving.BaseWSGIServer.allow_reuse_address = False

logger = logging.getLogger(__name__)

_app = Flask("kygl-app")
_app.json.ensure_ascii = False
_app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

# 前后端分离：允许跨域访问 /api/*，并放行 AUTH-TOKEN 请求头
CORS(
    _app,
    resources={r"/api/*": {"origins": "*"}},
    allow_headers=["Content-Type", "AUTH-TOKEN", "Authorization"],
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
)

_blueprints: list[Blueprint] = []


class DDetBlueprint(Blueprint):
    """自定义蓝图：创建时自动登记，get_app() 时统一注册（沿用模板写法）"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _blueprints.append(self)


def _validation_message(exc: ValidationError) -> str:
    """把 Pydantic 校验错误整理为一条中文提示（定位到字段名）。"""
    errors = exc.errors()
    if not errors:
        return "参数校验失败"
    first = errors[0]
    loc = ".".join(str(x) for x in first.get("loc", []) if x not in ("body",))
    msg = first.get("msg", "参数不合法")
    if msg == "Field required":
        msg = "不能为空"
    msg = msg.replace("Value error, ", "")
    return f"{loc}: {msg}" if loc else msg


@_app.errorhandler(ApiError)
def handle_api_error(e: ApiError):
    return CommonResponse.fail(code=e.code, message=e.message)


@_app.errorhandler(ValidationError)
def handle_validation_error(e: ValidationError):
    return CommonResponse.fail(code=400, message=_validation_message(e))


@_app.errorhandler(IntegrityError)
def handle_integrity_error(e: IntegrityError):
    logger.exception("Integrity error")
    return CommonResponse.fail(code=400, message="数据完整性校验失败：存在重复数据或关联记录不存在")


@_app.errorhandler(SQLAlchemyError)
def handle_sqlalchemy_error(e: SQLAlchemyError):
    logger.exception("Database error")
    return CommonResponse.fail(code=500, message="数据库操作失败，请稍后重试")


@_app.errorhandler(HTTPException)
def handle_http_error(e: HTTPException):
    if e.code == 404:
        return CommonResponse.fail(code=404, message="接口不存在")
    if e.code == 405:
        return CommonResponse.fail(code=405, message="请求方法不允许")
    return CommonResponse.fail(code=e.code or 400, message=e.description or "请求错误")


@_app.errorhandler(Exception)
def handle_global_exception(e: Exception):
    logger.exception("Unhandled error")
    return CommonResponse.fail(code=500, message="服务器内部错误，请稍后重试")


@_app.route("/api/v1/health", methods=["GET"])
def health():
    """健康检查：用于确认后端服务是否可用"""
    return CommonResponse.success({"status": "up"}, "ok")


def get_app() -> Flask:
    """获取并返回配置好的 Flask 应用实例（注册尚未登记的蓝图）"""
    for bp in _blueprints:
        _app.register_blueprint(bp)
    _blueprints.clear()
    return _app


## 在此处导入所有定义的蓝图（对应《python后台注意》第 2 条）##
from apps.routes.auth_routes import *  # noqa: E402,F401,F403
from apps.routes.project_routes import *  # noqa: E402,F401,F403
from apps.routes.paper_routes import *  # noqa: E402,F401,F403
from apps.routes.misc_routes import *  # noqa: E402,F401,F403

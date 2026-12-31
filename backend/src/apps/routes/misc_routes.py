"""Dashboard 看板、操作日志、用户选项与附件下载接口。"""
from flask import request, send_from_directory

from apps import DDetBlueprint
from apps.auth import jwt_required, require_perm
from apps.schemas.common import CommonResponse, PageResponse
from config import config
from db.services.dashboard_service import DashboardService
from db.services.log_service import LogService
from db.services.user_service import UserService

dashboard_bp = DDetBlueprint("dashboard", __name__, url_prefix="/api/v1/dashboard")
log_bp = DDetBlueprint("log", __name__, url_prefix="/api/v1/logs")
user_bp = DDetBlueprint("user", __name__, url_prefix="/api/v1/users")
file_bp = DDetBlueprint("files", __name__, url_prefix="/api/v1/files")


@dashboard_bp.route("/overview", methods=["GET"])
@jwt_required
def dashboard_overview():
    return CommonResponse.success(DashboardService.overview())


@log_bp.route("", methods=["GET"], strict_slashes=False)
@require_perm("log:list")
def list_logs():
    page_num = max(request.args.get("pageNum", default=1, type=int) or 1, 1)
    page_size = min(max(request.args.get("pageSize", default=10, type=int) or 10, 1), 100)
    keyword = (request.args.get("keyword") or "").strip() or None
    btype = request.args.get("businessType", type=int)
    total, rows = LogService.list_logs(keyword=keyword, page_num=page_num, page_size=page_size, business_type=btype)
    return PageResponse.success(total=total, page_num=page_num, page_size=page_size, data_list=rows)


@user_bp.route("/options", methods=["GET"])
@jwt_required
def user_options():
    return CommonResponse.success(UserService.options())


@file_bp.route("/<path:filename>", methods=["GET"])
def download_file(filename: str):
    """附件下载（文件名含 uuid，返回上传目录中的文件）。"""
    return send_from_directory(str(config.upload_path), filename, as_attachment=False)

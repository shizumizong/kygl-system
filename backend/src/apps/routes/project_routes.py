"""科研项目接口（RESTful，路径前缀 /api/v1/projects）。"""
import json
import uuid
from pathlib import Path

from flask import request
from werkzeug.utils import secure_filename

from apps import DDetBlueprint
from apps.auth import client_ip, current_username, jwt_required, require_perm
from apps.errors import ApiError
from apps.schemas.common import CommonResponse, PageResponse
from apps.schemas.project_vm import ProjectCreate, ProjectUpdate
from config import config
from db.services.log_service import LogService
from db.services.project_service import ProjectService

project_bp = DDetBlueprint("project", __name__, url_prefix="/api/v1/projects")

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "zip", "rar", "png", "jpg", "jpeg"}


def _paging():
    page_num = max(request.args.get("pageNum", default=1, type=int) or 1, 1)
    page_size = request.args.get("pageSize", default=10, type=int) or 10
    page_size = min(max(page_size, 1), 100)
    return page_num, page_size


@project_bp.route("", methods=["GET"], strict_slashes=False)
@jwt_required
def list_projects():
    page_num, page_size = _paging()
    total, rows = ProjectService.list_projects(
        keyword=(request.args.get("keyword") or "").strip() or None,
        category=(request.args.get("category") or "").strip() or None,
        status=(request.args.get("status") or "").strip() or None,
        leader=(request.args.get("leader") or "").strip() or None,
        sort_field=request.args.get("sortField", default="createTime"),
        sort_order=request.args.get("sortOrder", default="desc"),
        page_num=page_num,
        page_size=page_size,
    )
    return PageResponse.success(total=total, page_num=page_num, page_size=page_size, data_list=rows)


@project_bp.route("/options", methods=["GET"])
@jwt_required
def project_options():
    return CommonResponse.success(ProjectService.options())


@project_bp.route("/<string:project_id>", methods=["GET"])
@jwt_required
def get_project(project_id: str):
    data = ProjectService.get_project(project_id)
    if not data:
        raise ApiError(404, f"项目 {project_id} 不存在")
    return CommonResponse.success(data)


@project_bp.route("", methods=["POST"], strict_slashes=False)
@require_perm("project:add")
def create_project():
    req = ProjectCreate.model_validate(request.get_json(silent=True) or {})
    data = ProjectService.create(req)
    LogService.write(
        title="科研项目",
        business_type=1,
        method="POST",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=json.dumps(req.model_dump(mode="json"), ensure_ascii=False),
    )
    return CommonResponse.success(data, "新增项目成功")


@project_bp.route("/<string:project_id>", methods=["PUT"])
@require_perm("project:edit")
def update_project(project_id: str):
    req = ProjectUpdate.model_validate(request.get_json(silent=True) or {})
    data = ProjectService.update(project_id, req)
    LogService.write(
        title="科研项目",
        business_type=2,
        method="PUT",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=json.dumps(req.model_dump(mode="json"), ensure_ascii=False),
    )
    return CommonResponse.success(data, "修改项目成功")


@project_bp.route("/<string:project_id>", methods=["DELETE"])
@require_perm("project:delete")
def delete_project(project_id: str):
    data = ProjectService.delete(project_id)
    LogService.write(
        title="科研项目",
        business_type=3,
        method="DELETE",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=f"删除项目 {project_id} {data.get('projectName', '')}",
    )
    return CommonResponse.success(data, "删除项目成功")


@project_bp.route("/<string:project_id>/attachment", methods=["POST"])
@require_perm("project:upload")
def upload_attachment(project_id: str):
    if not ProjectService.get_project(project_id):
        raise ApiError(404, f"项目 {project_id} 不存在")
    file = request.files.get("file")
    if not file or not file.filename:
        raise ApiError(400, "请选择要上传的附件文件")

    original = secure_filename(file.filename)
    # 中文文件名经过 secure_filename 可能丢失扩展名，因此从原始文件名取扩展名
    ext = Path(file.filename).suffix.lower().lstrip(".")
    if not original:
        original = f"attachment.{ext}" if ext else "attachment"
    if ext not in ALLOWED_EXTENSIONS:
        raise ApiError(400, "不支持的附件类型，仅支持 PDF/Office/压缩包/图片")

    max_bytes = config.upload.max_size_mb * 1024 * 1024
    content = file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise ApiError(400, f"附件大小不能超过 {config.upload.max_size_mb}MB")
    if len(content) == 0:
        raise ApiError(400, "附件内容为空")

    rel_dir = Path("attachments") / project_id
    target_dir = config.upload_path / rel_dir
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.{ext}"
    (target_dir / filename).write_bytes(content)

    rel_path = (rel_dir / filename).as_posix()
    ProjectService.set_attachment(project_id, rel_path)
    LogService.write(
        title="科研项目",
        business_type=5,
        method="POST",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=f"项目 {project_id} 上传附件 {file.filename}",
    )
    return CommonResponse.success({"projectId": project_id, "attachment": rel_path, "url": f"/api/v1/files/{rel_path}"}, "附件上传成功")

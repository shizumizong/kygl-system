"""论文接口（RESTful，路径前缀 /api/v1/papers）。"""
import json

from flask import request

from apps import DDetBlueprint
from apps.auth import client_ip, current_username, jwt_required, require_perm
from apps.errors import ApiError
from apps.schemas.common import CommonResponse, PageResponse
from apps.schemas.paper_vm import PaperCreate, PaperUpdate
from db.services.log_service import LogService
from db.services.paper_service import PaperService

paper_bp = DDetBlueprint("paper", __name__, url_prefix="/api/v1/papers")


def _paging():
    page_num = max(request.args.get("pageNum", default=1, type=int) or 1, 1)
    page_size = request.args.get("pageSize", default=10, type=int) or 10
    return page_num, min(max(page_size, 1), 100)


def _parse_bool(value):
    if value is None or value == "":
        return None
    if value.lower() in ("true", "1", "yes"):
        return True
    if value.lower() in ("false", "0", "no"):
        return False
    return None


@paper_bp.route("", methods=["GET"], strict_slashes=False)
@jwt_required
def list_papers():
    page_num, page_size = _paging()
    year_raw = request.args.get("year", type=int)
    total, rows = PaperService.list_papers(
        keyword=(request.args.get("keyword") or "").strip() or None,
        project_id=(request.args.get("projectId") or "").strip() or None,
        project_name=(request.args.get("projectName") or "").strip() or None,
        category=(request.args.get("category") or "").strip() or None,
        status=(request.args.get("status") or "").strip() or None,
        is_representative=_parse_bool(request.args.get("isRepresentative")),
        year=year_raw,
        sort_field=request.args.get("sortField", default="createTime"),
        sort_order=request.args.get("sortOrder", default="desc"),
        page_num=page_num,
        page_size=page_size,
    )
    return PageResponse.success(total=total, page_num=page_num, page_size=page_size, data_list=rows)


@paper_bp.route("/<int:paper_id>", methods=["GET"])
@jwt_required
def get_paper(paper_id: int):
    data = PaperService.get_paper(paper_id)
    if not data:
        raise ApiError(404, f"论文 {paper_id} 不存在")
    return CommonResponse.success(data)


@paper_bp.route("", methods=["POST"], strict_slashes=False)
@require_perm("paper:add")
def create_paper():
    req = PaperCreate.model_validate(request.get_json(silent=True) or {})
    data = PaperService.create(req)
    LogService.write(
        title="论文管理",
        business_type=1,
        method="POST",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=json.dumps(req.model_dump(mode="json"), ensure_ascii=False),
    )
    return CommonResponse.success(data, "新增论文成功")


@paper_bp.route("/<int:paper_id>", methods=["PUT"])
@require_perm("paper:edit")
def update_paper(paper_id: int):
    req = PaperUpdate.model_validate(request.get_json(silent=True) or {})
    data = PaperService.update(paper_id, req)
    LogService.write(
        title="论文管理",
        business_type=2,
        method="PUT",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=json.dumps(req.model_dump(mode="json"), ensure_ascii=False),
    )
    return CommonResponse.success(data, "修改论文成功")


@paper_bp.route("/<int:paper_id>", methods=["DELETE"])
@require_perm("paper:delete")
def delete_paper(paper_id: int):
    data = PaperService.delete(paper_id)
    LogService.write(
        title="论文管理",
        business_type=3,
        method="DELETE",
        oper_name=current_username(),
        oper_url=request.path,
        oper_ip=client_ip(),
        oper_param=f"删除论文 {paper_id} {data.get('title', '')}",
    )
    return CommonResponse.success(data, "删除论文成功")

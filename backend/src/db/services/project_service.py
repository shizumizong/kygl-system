"""科研项目服务（参考 flask-teach 的 db/services/*_service.py 静态方法风格）。"""
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from apps.errors import ApiError
from apps.schemas.project_vm import ProjectCreate, ProjectUpdate
from db import Session, engine
from db.models.paper import ResearchPaper
from db.models.project import ResearchProject
from db.models.sys_user import SysUser

SORT_FIELDS = {
    "projectId": "project_id",
    "startDate": "start_date",
    "endDate": "end_date",
    "budget": "budget",
    "createTime": "create_time",
}


class ProjectService:
    @staticmethod
    def _serialize(project: ResearchProject, with_papers: bool = False) -> Dict[str, Any]:
        data = {
            "projectId": project.project_id,
            "projectName": project.project_name,
            "category": project.category,
            "leader": project.leader,
            "leaderName": project.leader_user.nick_name if project.leader_user else project.leader,
            "leaderDept": project.leader_user.dept.dept_name if project.leader_user and project.leader_user.dept else "",
            "startDate": project.start_date.strftime("%Y-%m-%d") if project.start_date else None,
            "endDate": project.end_date.strftime("%Y-%m-%d") if project.end_date else None,
            "budget": float(project.budget) if project.budget is not None else 0.0,
            "status": project.status,
            "attachment": project.attachment or "",
            "createTime": project.create_time.strftime("%Y-%m-%d %H:%M:%S") if project.create_time else None,
            "updateTime": project.update_time.strftime("%Y-%m-%d %H:%M:%S") if project.update_time else None,
            "paperCount": len(project.papers),
        }
        if with_papers:
            data["papers"] = [PaperService.to_dict(p) for p in project.papers]
        return data

    @staticmethod
    def list_projects(
        keyword: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        leader: Optional[str] = None,
        sort_field: str = "createTime",
        sort_order: str = "desc",
        page_num: int = 1,
        page_size: int = 10,
    ) -> Tuple[int, List[Dict[str, Any]]]:
        with Session(engine) as session:
            query = session.query(ResearchProject)
            if keyword:
                like = f"%{keyword}%"
                query = query.filter(or_(ResearchProject.project_name.like(like), ResearchProject.project_id.like(like)))
            if category:
                query = query.filter(ResearchProject.category == category)
            if status:
                query = query.filter(ResearchProject.status == status)
            if leader:
                query = query.filter(ResearchProject.leader == leader)

            total = query.count()
            column = getattr(ResearchProject, SORT_FIELDS.get(sort_field, "create_time"))
            query = query.order_by(column.asc() if sort_order.lower() == "asc" else column.desc())
            rows = query.offset((page_num - 1) * page_size).limit(page_size).all()
            return total, [ProjectService._serialize(r) for r in rows]

    @staticmethod
    def get_project(project_id: str) -> Optional[Dict[str, Any]]:
        with Session(engine) as session:
            project = session.query(ResearchProject).filter(ResearchProject.project_id == project_id).first()
            return ProjectService._serialize(project, with_papers=True) if project else None

    @staticmethod
    def options() -> List[Dict[str, str]]:
        with Session(engine) as session:
            rows = (
                session.query(ResearchProject.project_id, ResearchProject.project_name, ResearchProject.status)
                .order_by(ResearchProject.create_time.desc())
                .all()
            )
            return [{"projectId": r[0], "projectName": r[1], "status": r[2]} for r in rows]

    @staticmethod
    def _ensure_leader(session, username: str) -> None:
        exists = session.query(SysUser).filter(SysUser.username == username).first()
        if not exists:
            raise ApiError(400, f"项目负责人“{username}”不存在")
        if exists.status != "0":
            raise ApiError(400, f"项目负责人“{username}”已停用")

    @staticmethod
    def create(req: ProjectCreate) -> Dict[str, Any]:
        with Session(engine) as session:
            if session.query(ResearchProject).filter(ResearchProject.project_id == req.project_id).first():
                raise ApiError(400, f"项目编号 {req.project_id} 已存在")
            ProjectService._ensure_leader(session, req.leader)
            project = ResearchProject(
                project_id=req.project_id,
                project_name=req.project_name,
                category=req.category,
                leader=req.leader,
                start_date=req.start_date,
                end_date=req.end_date,
                budget=req.budget,
                status=req.status,
                attachment=req.attachment,
                create_time=datetime.now(),
                update_time=datetime.now(),
            )
            session.add(project)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ApiError(400, "项目编号已存在或负责人不存在")
            session.refresh(project)
            return ProjectService._serialize(project)

    @staticmethod
    def update(project_id: str, req: ProjectUpdate) -> Dict[str, Any]:
        with Session(engine) as session:
            project = session.query(ResearchProject).filter(ResearchProject.project_id == project_id).first()
            if not project:
                raise ApiError(404, f"项目 {project_id} 不存在")
            ProjectService._ensure_leader(session, req.leader)
            project.project_name = req.project_name
            project.category = req.category
            project.leader = req.leader
            project.start_date = req.start_date
            project.end_date = req.end_date
            project.budget = req.budget
            project.status = req.status
            if req.attachment is not None:
                project.attachment = req.attachment
            project.update_time = datetime.now()
            session.commit()
            session.refresh(project)
            return ProjectService._serialize(project)

    @staticmethod
    def delete(project_id: str) -> Dict[str, Any]:
        with Session(engine) as session:
            project = session.query(ResearchProject).filter(ResearchProject.project_id == project_id).first()
            if not project:
                raise ApiError(404, f"项目 {project_id} 不存在")
            # 论文表外键为 ON DELETE SET NULL：解除关联但保留论文
            session.query(ResearchPaper).filter(ResearchPaper.project_id == project_id).update(
                {ResearchPaper.project_id: None}, synchronize_session=False
            )
            name = project.project_name
            session.delete(project)
            session.commit()
            return {"projectId": project_id, "projectName": name}

    @staticmethod
    def set_attachment(project_id: str, path: str) -> Dict[str, Any]:
        with Session(engine) as session:
            project = session.query(ResearchProject).filter(ResearchProject.project_id == project_id).first()
            if not project:
                raise ApiError(404, f"项目 {project_id} 不存在")
            project.attachment = path
            project.update_time = datetime.now()
            session.commit()
            return {"projectId": project_id, "attachment": path}


# 放在文件末尾避免循环导入：PaperService 仅在序列化论文时使用
from db.services.paper_service import PaperService  # noqa: E402

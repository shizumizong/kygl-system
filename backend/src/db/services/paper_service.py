"""论文服务。"""
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import or_

from apps.errors import ApiError
from apps.schemas.paper_vm import PaperCreate, PaperUpdate
from db import Session, engine
from db.models.paper import ResearchPaper
from db.models.project import ResearchProject


class PaperService:
    @staticmethod
    def to_dict(paper: ResearchPaper) -> Dict[str, Any]:
        return {
            "paperId": paper.paper_id,
            "title": paper.title,
            "authors": paper.authors,
            "journal": paper.journal or "",
            "publicationYear": paper.publication_year,
            "doi": paper.doi or "",
            "projectId": paper.project_id or "",
            "projectName": paper.project.project_name if paper.project else "",
            "fileUrl": paper.file_url or "",
            "isRepresentative": bool(paper.is_representative),
            "createTime": paper.create_time.strftime("%Y-%m-%d %H:%M:%S") if paper.create_time else None,
        }

    @staticmethod
    def list_papers(
        keyword: Optional[str] = None,
        project_id: Optional[str] = None,
        project_name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        is_representative: Optional[bool] = None,
        year: Optional[int] = None,
        sort_field: str = "createTime",
        sort_order: str = "desc",
        page_num: int = 1,
        page_size: int = 10,
    ) -> Tuple[int, List[Dict[str, Any]]]:
        with Session(engine) as session:
            query = session.query(ResearchPaper).outerjoin(
                ResearchProject, ResearchPaper.project_id == ResearchProject.project_id
            )
            if keyword:
                like = f"%{keyword}%"
                query = query.filter(
                    or_(
                        ResearchPaper.title.like(like),
                        ResearchPaper.authors.like(like),
                        ResearchPaper.journal.like(like),
                        ResearchPaper.doi.like(like),
                        ResearchProject.project_name.like(like),
                    )
                )
            if project_id:
                query = query.filter(ResearchPaper.project_id == project_id)
            if project_name:
                query = query.filter(ResearchProject.project_name.like(f"%{project_name}%"))
            if category:
                query = query.filter(ResearchProject.category == category)
            if status:
                query = query.filter(ResearchProject.status == status)
            if is_representative is not None:
                query = query.filter(ResearchPaper.is_representative.is_(is_representative))
            if year is not None:
                query = query.filter(ResearchPaper.publication_year == year)

            total = query.count()
            sort_map = {
                "year": ResearchPaper.publication_year,
                "createTime": ResearchPaper.create_time,
                "title": ResearchPaper.title,
                "paperId": ResearchPaper.paper_id,
            }
            column = sort_map.get(sort_field, ResearchPaper.create_time)
            query = query.order_by(column.asc() if sort_order.lower() == "asc" else column.desc(), ResearchPaper.paper_id.desc())
            rows = query.offset((page_num - 1) * page_size).limit(page_size).all()
            return total, [PaperService.to_dict(r) for r in rows]

    @staticmethod
    def get_paper(paper_id: int) -> Optional[Dict[str, Any]]:
        with Session(engine) as session:
            paper = session.query(ResearchPaper).filter(ResearchPaper.paper_id == paper_id).first()
            return PaperService.to_dict(paper) if paper else None

    @staticmethod
    def _ensure_project(session, project_id: Optional[str]) -> None:
        if project_id:
            exists = session.query(ResearchProject).filter(ResearchProject.project_id == project_id).first()
            if not exists:
                raise ApiError(400, f"所属项目 {project_id} 不存在")

    @staticmethod
    def create(req: PaperCreate) -> Dict[str, Any]:
        with Session(engine) as session:
            PaperService._ensure_project(session, req.project_id)
            paper = ResearchPaper(
                title=req.title,
                authors=req.authors,
                journal=req.journal,
                publication_year=req.publication_year,
                doi=req.doi,
                project_id=req.project_id,
                file_url=req.file_url,
                is_representative=req.is_representative,
                create_time=datetime.now(),
                update_time=datetime.now(),
            )
            session.add(paper)
            session.commit()
            session.refresh(paper)
            return PaperService.to_dict(paper)

    @staticmethod
    def update(paper_id: int, req: PaperUpdate) -> Dict[str, Any]:
        with Session(engine) as session:
            paper = session.query(ResearchPaper).filter(ResearchPaper.paper_id == paper_id).first()
            if not paper:
                raise ApiError(404, f"论文 {paper_id} 不存在")
            PaperService._ensure_project(session, req.project_id)
            paper.title = req.title
            paper.authors = req.authors
            paper.journal = req.journal
            paper.publication_year = req.publication_year
            paper.doi = req.doi
            paper.project_id = req.project_id
            paper.file_url = req.file_url
            paper.is_representative = req.is_representative
            paper.update_time = datetime.now()
            session.commit()
            session.refresh(paper)
            return PaperService.to_dict(paper)

    @staticmethod
    def delete(paper_id: int) -> Dict[str, Any]:
        with Session(engine) as session:
            paper = session.query(ResearchPaper).filter(ResearchPaper.paper_id == paper_id).first()
            if not paper:
                raise ApiError(404, f"论文 {paper_id} 不存在")
            title = paper.title
            session.delete(paper)
            session.commit()
            return {"paperId": paper_id, "title": title}

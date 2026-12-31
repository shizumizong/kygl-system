"""Dashboard 看板统计服务（实时从数据库查询）。"""
from datetime import date
from typing import Any, Dict, List

from sqlalchemy import func

from db import Session, engine
from db.models.paper import ResearchPaper
from db.models.project import ResearchProject
from db.models.sys_dept import SysDept
from db.models.sys_user import SysUser
from db.services.log_service import LogService

CATEGORIES = ["国家级", "省部级", "横向", "校级"]


class DashboardService:
    @staticmethod
    def overview() -> Dict[str, Any]:
        current_year = date.today().year
        years = list(range(current_year - 4, current_year + 1))

        with Session(engine) as session:
            # 1. 统计卡片
            project_total = session.query(func.count(ResearchProject.project_id)).scalar() or 0
            paper_total = session.query(func.count(ResearchPaper.paper_id)).scalar() or 0
            ongoing_projects = (
                session.query(func.count(ResearchProject.project_id))
                .filter(ResearchProject.status == "进行中")
                .scalar()
                or 0
            )
            this_year_papers = (
                session.query(func.count(ResearchPaper.paper_id))
                .filter(ResearchPaper.publication_year == current_year)
                .scalar()
                or 0
            )

            # 2. 近 5 年论文发表趋势
            trend_rows = (
                session.query(ResearchPaper.publication_year, func.count(ResearchPaper.paper_id))
                .filter(ResearchPaper.publication_year.in_(years))
                .group_by(ResearchPaper.publication_year)
                .all()
            )
            trend_map = {int(y): int(c) for y, c in trend_rows if y is not None}
            paper_trend = [{"year": str(y), "count": trend_map.get(y, 0)} for y in years]

            # 3. 项目类别分布
            cat_rows = (
                session.query(ResearchProject.category, func.count(ResearchProject.project_id))
                .group_by(ResearchProject.category)
                .all()
            )
            cat_map = {c: int(n) for c, n in cat_rows}
            category_distribution = [{"name": c, "value": cat_map.get(c, 0)} for c in CATEGORIES]
            for c, n in cat_map.items():
                if c not in CATEGORIES:
                    category_distribution.append({"name": c, "value": n})

            # 4. 各部门/负责人项目数量排行（按负责人统计，并带出部门）
            leader_rows = (
                session.query(
                    ResearchProject.leader,
                    SysUser.nick_name,
                    SysDept.dept_name,
                    func.count(ResearchProject.project_id),
                )
                .outerjoin(SysUser, ResearchProject.leader == SysUser.username)
                .outerjoin(SysDept, SysUser.dept_id == SysDept.dept_id)
                .group_by(ResearchProject.leader, SysUser.nick_name, SysDept.dept_name)
                .order_by(func.count(ResearchProject.project_id).desc())
                .limit(8)
                .all()
            )
            leader_ranking: List[Dict[str, Any]] = [
                {
                    "leader": leader,
                    "name": nick_name or leader,
                    "dept": dept_name or "未分配部门",
                    "count": int(count),
                }
                for leader, nick_name, dept_name, count in leader_rows
            ]

            # 5. 近期动态：最近 10 条操作日志
            recent_logs = LogService.recent(10)

        return {
            "cards": {
                "projectTotal": int(project_total),
                "paperTotal": int(paper_total),
                "ongoingProjects": int(ongoing_projects),
                "thisYearPapers": int(this_year_papers),
                "currentYear": current_year,
            },
            "paperTrend": paper_trend,
            "categoryDistribution": category_distribution,
            "leaderRanking": leader_ranking,
            "recentLogs": recent_logs,
        }

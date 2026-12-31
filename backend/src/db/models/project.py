"""科研项目表 research_project（对应任务书“科研项目管理表”）"""
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.models.base import Base


class ResearchProject(Base):
    __tablename__ = "research_project"
    __table_args__ = {"comment": "科研项目表"}

    project_id: Mapped[str] = mapped_column(String(20), primary_key=True, comment="项目编号，如 KY-2026-001")
    project_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="项目名称")
    category: Mapped[str] = mapped_column(String(20), nullable=False, comment="项目类别：国家级/省部级/横向/校级")
    leader: Mapped[str] = mapped_column(
        String(64), ForeignKey("sys_users.username", onupdate="CASCADE"), nullable=False, comment="项目负责人（关联 sys_users.username）"
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False, comment="开始日期")
    end_date: Mapped[Optional[date]] = mapped_column(Date, comment="结束日期")
    budget: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, comment="经费预算（万元）")
    status: Mapped[str] = mapped_column(String(10), nullable=False, default="进行中", comment="状态：进行中/已结题/延期/终止")
    attachment: Mapped[Optional[str]] = mapped_column(String(200), comment="附件路径")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    leader_user: Mapped[Optional["SysUser"]] = relationship(  # noqa: F821
        "SysUser",
        primaryjoin="ResearchProject.leader == SysUser.username",
        foreign_keys="ResearchProject.leader",
        viewonly=True,
    )
    papers: Mapped[List["ResearchPaper"]] = relationship(  # noqa: F821
        back_populates="project", order_by="ResearchPaper.publication_year.desc()", lazy="selectin"
    )

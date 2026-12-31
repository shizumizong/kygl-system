"""论文管理表 research_paper（对应任务书“论文管理表”）"""
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.models.base import Base


class ResearchPaper(Base):
    __tablename__ = "research_paper"
    __table_args__ = {"comment": "论文管理表"}

    paper_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="论文ID")
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="论文标题")
    authors: Mapped[str] = mapped_column(String(200), nullable=False, comment="作者列表，逗号分隔")
    journal: Mapped[Optional[str]] = mapped_column(String(100), comment="发表期刊/会议名称")
    publication_year: Mapped[Optional[int]] = mapped_column(Integer, comment="发表年份")
    doi: Mapped[Optional[str]] = mapped_column(String(50), comment="DOI号")
    project_id: Mapped[Optional[str]] = mapped_column(
        String(20), ForeignKey("research_project.project_id", ondelete="SET NULL", onupdate="CASCADE"), comment="所属项目"
    )
    file_url: Mapped[Optional[str]] = mapped_column(String(200), comment="PDF全文链接")
    is_representative: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否代表性成果")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    update_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    project: Mapped[Optional["ResearchProject"]] = relationship(back_populates="papers")  # noqa: F821

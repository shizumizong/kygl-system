"""论文接口数据类型定义。"""
from typing import Optional

from pydantic import ConfigDict, Field, field_validator

from apps.schemas.common import BaseResponse


class PaperBase(BaseResponse):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200, description="论文标题")
    authors: str = Field(min_length=1, max_length=200, description="作者列表（逗号分隔）")
    journal: Optional[str] = Field(default=None, max_length=100, description="发表期刊/会议")
    publication_year: Optional[int] = Field(default=None, ge=1900, le=2100, description="发表年份")
    doi: Optional[str] = Field(default=None, max_length=50, description="DOI 号")
    project_id: Optional[str] = Field(default=None, max_length=20, description="所属项目编号，可为空")
    file_url: Optional[str] = Field(default=None, max_length=200, description="PDF 全文链接")
    is_representative: bool = Field(default=False, description="是否代表性成果")

    @field_validator("journal", "doi", "project_id", "file_url", mode="before")
    @classmethod
    def blank_to_none(cls, v):
        if isinstance(v, str) and not v.strip():
            return None
        return v


class PaperCreate(PaperBase):
    pass


class PaperUpdate(PaperBase):
    pass

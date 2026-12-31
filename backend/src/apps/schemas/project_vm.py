"""科研项目接口数据类型定义（对应 flask-teach 的 apps/schemas/*_vm.py）。"""
from datetime import date
from typing import Literal, Optional

from pydantic import ConfigDict, Field, field_validator, model_validator

from apps.schemas.common import BaseResponse

CategoryType = Literal["国家级", "省部级", "横向", "校级"]
StatusType = Literal["进行中", "已结题", "延期", "终止"]


class ProjectBase(BaseResponse):
    model_config = ConfigDict(str_strip_whitespace=True)

    project_name: str = Field(min_length=1, max_length=100, description="项目名称")
    category: CategoryType = Field(description="项目类别")
    leader: str = Field(min_length=1, max_length=64, description="项目负责人（用户名）")
    start_date: date = Field(description="开始日期")
    end_date: Optional[date] = Field(default=None, description="结束日期")
    budget: float = Field(default=0, ge=0, le=9999999999.99, description="经费预算（万元）")
    status: StatusType = Field(default="进行中", description="项目状态")
    attachment: Optional[str] = Field(default=None, max_length=200, description="附件路径")

    @field_validator("end_date", "attachment", mode="before")
    @classmethod
    def empty_to_none(cls, v):
        if isinstance(v, str) and not v.strip():
            return None
        return v

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("结束日期不能早于开始日期")
        return self


class ProjectCreate(ProjectBase):
    project_id: str = Field(pattern=r"^[A-Z]{2,6}-\d{4}-\d{3,4}$", description="项目编号，如 KY-2026-001")

    @field_validator("project_id", mode="before")
    @classmethod
    def upper_project_id(cls, v):
        if isinstance(v, str):
            return v.strip().upper()
        return v


class ProjectUpdate(ProjectBase):
    """更新项目：project_id 位于 URL 路径中，请求体不包含主键"""

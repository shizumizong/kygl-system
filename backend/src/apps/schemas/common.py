"""通用响应数据模型（对应 flask-teach 的 apps/schemas/common.py）。

- CommonResponse：统一响应 {code, msg, data}，提供 success / fail 两个类方法
- PageResponse：分页响应，data 为 {data, pageSize, pageNum, total}
- BaseResponse：业务数据模型基类（from_attributes 便于由 ORM 对象构造）

与模板的差异：success/fail 返回 Flask Response（Content-Type: application/json），
fail 的 HTTP 状态码与业务码保持一致，便于前端 axios 拦截器统一处理 401/403。
"""
from datetime import datetime
from typing import Any, Generic, List, Optional, TypeVar

from flask import Response
from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


def _json(payload: str, status: int = 200) -> Response:
    """把 Pydantic 序列化后的 JSON 字符串包装为 Flask 响应。"""
    return Response(payload, status=status, mimetype="application/json; charset=utf-8")


class CommonResponse(BaseModel, Generic[T]):
    code: int = Field(default=200, description="响应码")
    msg: str = Field(default="success", description="响应消息")
    data: Optional[Any] = Field(default=None, description="返回的数据体")

    @classmethod
    def success(cls, data: Optional[Any] = None, message: str = "success") -> Response:
        """成功响应"""
        return _json(cls(code=200, msg=message, data=data).model_dump_json())

    @classmethod
    def fail(cls, code: int = 400, message: str = "error") -> Response:
        """失败响应（HTTP 状态码与业务码一致）"""
        return _json(cls(code=code, msg=message, data=None).model_dump_json(), status=code)


class PageData(BaseModel, Generic[T]):
    """分页数据内部结构（与模板保持一致：data / pageSize / pageNum / total）"""
    data: List[T] = Field(default_factory=list, description="当前页数据")
    pageSize: int = Field(default=10, ge=1, le=100, description="每页记录数")
    pageNum: int = Field(default=1, ge=1, description="当前页码")
    total: int = Field(default=0, description="总记录数")


class PageResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    code: int = Field(default=200, description="响应码")
    msg: str = Field(default="success", description="响应消息")
    data: Optional[PageData[T]] = Field(default=None, description="分页数据")

    @classmethod
    def success(cls, total: int, page_num: int, page_size: int, data_list: List[Any]) -> Response:
        """分页成功响应：{code, msg, data: {data: [...], pageSize, pageNum, total}}"""
        page_data = PageData[T](data=data_list, pageSize=page_size, pageNum=page_num, total=total)
        return _json(cls(code=200, msg="success", data=page_data).model_dump_json())

    @classmethod
    def error(cls, code: int, message: str) -> Response:
        """分页失败响应"""
        return _json(cls(code=code, msg=message, data=None).model_dump_json(), status=code)


class BaseResponse(BaseModel):
    """业务数据模型基类：支持从 ORM 对象（from_attributes）构造。"""
    model_config = ConfigDict(from_attributes=True)

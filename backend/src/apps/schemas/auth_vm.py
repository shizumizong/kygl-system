"""登录认证相关的 Pydantic 数据模型。"""
from pydantic import ConfigDict, Field

from apps.schemas.common import BaseResponse


class LoginRequest(BaseResponse):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=1, max_length=64, description="用户名")
    password: str = Field(min_length=1, max_length=64, description="密码")

"""业务异常定义。"""


class ApiError(Exception):
    """可预期的业务异常，携带业务码与提示信息"""

    def __init__(self, code: int = 400, message: str = "请求错误"):
        super().__init__(message)
        self.code = code
        self.message = message

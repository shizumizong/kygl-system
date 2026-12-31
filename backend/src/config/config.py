"""
应用配置管理模块（参考 flask-teach 的 pydantic-settings 配置结构）。

所有配置项均可在 backend/.env 中覆盖，嵌套配置以“前缀_字段”命名，
例如 MYSQL_USERNAME 对应 mysql.username；APP_PORT 对应 app.port。
"""
from pathlib import Path
from urllib.parse import quote_plus

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
SRC_DIR = BACKEND_DIR / "src"


class _AppConfig(BaseModel):
    host: str = "127.0.0.1"
    port: int = 5000
    debug: bool = False


class _LogConfig(BaseModel):
    level: str = "INFO"


class _MySQLConfig(BaseModel):
    username: str = "root"
    password: str = "123456"
    host: str = "127.0.0.1"
    port: int = 3306
    database: str = "vueworkdb_teach"

    @property
    def password_quoted(self) -> str:
        return quote_plus(self.password)

    @property
    def url(self) -> str:
        return (
            f"mysql+pymysql://{self.username}:{self.password_quoted}"
            f"@{self.host}:{self.port}/{self.database}?charset=utf8mb4"
        )


class _JwtConfig(BaseModel):
    secret: str = "kygl-research-platform-jwt-secret-2026-change-me"
    algorithm: str = "HS256"
    expire_minutes: int = 480


class _UploadConfig(BaseModel):
    dir: str = "uploads"
    max_size_mb: int = 10


class _Config(BaseSettings):
    """整体配置：从 backend/.env 加载环境变量"""

    model_config = SettingsConfigDict(
        env_file=[
            str(BACKEND_DIR / ".env"),
            str(BACKEND_DIR / ".env.example"),
        ],
        env_file_encoding="utf-8",
        env_nested_delimiter="_",
        extra="ignore",
    )

    base_path: Path = Field(default=SRC_DIR)
    backend_path: Path = Field(default=BACKEND_DIR)

    app: _AppConfig = Field(default_factory=_AppConfig)
    log: _LogConfig = Field(default_factory=_LogConfig)
    mysql: _MySQLConfig = Field(default_factory=_MySQLConfig)
    jwt: _JwtConfig = Field(default_factory=_JwtConfig)
    upload: _UploadConfig = Field(default_factory=_UploadConfig)

    @property
    def upload_path(self) -> Path:
        p = Path(self.upload.dir)
        if not p.is_absolute():
            p = self.backend_path / p
        p.mkdir(parents=True, exist_ok=True)
        return p


config = _Config()

"""系统角色表 sys_roles / 用户角色关联表 sys_user_roles"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.models.base import Base


class SysRole(Base):
    __tablename__ = "sys_roles"
    __table_args__ = {"comment": "系统角色表"}

    role_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    role_name: Mapped[str] = mapped_column(String(128), nullable=False)
    role_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    remark: Mapped[Optional[str]] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(1), default="0")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now)

    users: Mapped[List["SysUser"]] = relationship(  # noqa: F821
        secondary="sys_user_roles", back_populates="roles", lazy="selectin"
    )
    menus: Mapped[List["SysMenu"]] = relationship(  # noqa: F821
        secondary="sys_role_menus", back_populates="roles", lazy="selectin"
    )


class SysUserRole(Base):
    __tablename__ = "sys_user_roles"
    __table_args__ = (UniqueConstraint("user_id", "role_id", name="uk_user_role"), {"comment": "用户角色关联表"})

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sys_users.user_id", ondelete="CASCADE"), nullable=False)
    role_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sys_roles.role_id", ondelete="CASCADE"), nullable=False)

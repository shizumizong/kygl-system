"""系统菜单表 sys_menus / 角色菜单关联表 sys_role_menus"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.models.base import Base


class SysMenu(Base):
    __tablename__ = "sys_menus"
    __table_args__ = {"comment": "系统菜单与权限表"}

    menu_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    menu_name: Mapped[str] = mapped_column(String(128), nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(BigInteger, default=0)
    sort: Mapped[Optional[int]] = mapped_column(Integer, default=0)
    icon: Mapped[Optional[str]] = mapped_column(String(128))
    path: Mapped[Optional[str]] = mapped_column(String(128))
    component: Mapped[Optional[str]] = mapped_column(String(255))
    menu_type: Mapped[str] = mapped_column(String(1), default="C", comment="M目录 C菜单 F按钮")
    permission: Mapped[Optional[str]] = mapped_column(String(64), comment="权限标识，如 project:add")
    status: Mapped[str] = mapped_column(String(1), default="0")
    create_time: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.now)

    roles: Mapped[List["SysRole"]] = relationship(  # noqa: F821
        secondary="sys_role_menus", back_populates="menus", lazy="selectin"
    )


class SysRoleMenu(Base):
    __tablename__ = "sys_role_menus"
    __table_args__ = (UniqueConstraint("role_id", "menu_id", name="uk_role_menu"), {"comment": "角色菜单关联表"})

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sys_roles.role_id", ondelete="CASCADE"), nullable=False)
    menu_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sys_menus.menu_id", ondelete="CASCADE"), nullable=False)

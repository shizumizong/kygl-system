"""用户服务：提供负责人下拉选项。"""
from typing import Any, Dict, List

from db import Session, engine
from db.models.sys_user import SysUser


class UserService:
    @staticmethod
    def options() -> List[Dict[str, Any]]:
        with Session(engine) as session:
            rows = (
                session.query(SysUser)
                .filter(SysUser.status == "0")
                .order_by(SysUser.user_id.asc())
                .all()
            )
            return [
                {
                    "username": u.username,
                    "nickName": u.nick_name or u.username,
                    "deptId": u.dept_id,
                    "deptName": u.dept.dept_name if u.dept else "",
                }
                for u in rows
            ]

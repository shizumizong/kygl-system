"""操作日志服务：记录登录、新增、修改、删除、上传等操作。"""
from datetime import datetime
from typing import Optional, Tuple

from sqlalchemy import or_

from db import Session, engine
from db.models.oper_log import OperLog

# 操作类型：0其他 1新增 2修改 3删除 4登录 5上传 6退出
BUSINESS_TYPE_LABELS = {
    0: "其他",
    1: "新增",
    2: "修改",
    3: "删除",
    4: "登录",
    5: "上传",
    6: "退出",
}


class LogService:
    @staticmethod
    def write(
        title: str,
        business_type: int,
        method: str,
        oper_name: str,
        oper_url: str,
        oper_ip: Optional[str] = None,
        oper_param: Optional[str] = None,
        status: str = "0",
    ) -> None:
        try:
            with Session(engine) as session:
                log = OperLog(
                    title=title,
                    business_type=business_type,
                    method=method[:255],
                    oper_name=oper_name[:64],
                    oper_url=oper_url[:255],
                    oper_ip=(oper_ip or "")[:64],
                    oper_param=(oper_param or "")[:1024],
                    status=status,
                    create_time=datetime.now(),
                )
                session.add(log)
                session.commit()
        except Exception:  # 日志写入失败不影响主业务
            import logging

            logging.getLogger(__name__).exception("写入操作日志失败")

    @staticmethod
    def recent(limit: int = 10) -> list:
        with Session(engine) as session:
            rows = (
                session.query(OperLog)
                .order_by(OperLog.create_time.desc(), OperLog.oper_id.desc())
                .limit(limit)
                .all()
            )
            return [LogService.to_dict(r) for r in rows]

    @staticmethod
    def list_logs(
        keyword: Optional[str] = None,
        page_num: int = 1,
        page_size: int = 10,
        business_type: Optional[int] = None,
    ) -> Tuple[int, list]:
        with Session(engine) as session:
            query = session.query(OperLog)
            if keyword:
                like = f"%{keyword}%"
                query = query.filter(
                    or_(OperLog.title.like(like), OperLog.oper_name.like(like), OperLog.oper_url.like(like))
                )
            if business_type is not None:
                query = query.filter(OperLog.business_type == business_type)
            total = query.count()
            rows = (
                query.order_by(OperLog.create_time.desc(), OperLog.oper_id.desc())
                .offset((page_num - 1) * page_size)
                .limit(page_size)
                .all()
            )
            return total, [LogService.to_dict(r) for r in rows]

    @staticmethod
    def to_dict(log: OperLog) -> dict:
        return {
            "operId": log.oper_id,
            "title": log.title,
            "businessType": log.business_type,
            "businessLabel": BUSINESS_TYPE_LABELS.get(log.business_type, "其他"),
            "method": log.method,
            "operName": log.oper_name,
            "operUrl": log.oper_url,
            "operIp": log.oper_ip,
            "operParam": log.oper_param,
            "status": log.status,
            "createTime": log.create_time.strftime("%Y-%m-%d %H:%M:%S") if log.create_time else None,
        }

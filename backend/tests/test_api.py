"""接口测试：认证、项目 CRUD、论文 CRUD、权限、上传、看板统计。

运行：cd backend && ../.venv/Scripts/python.exe -m pytest -q
"""
import io
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR / "src"))

from apps import get_app  # noqa: E402
from db import Session, engine  # noqa: E402
from db.models.paper import ResearchPaper  # noqa: E402
from db.models.project import ResearchProject  # noqa: E402

TEST_PROJECT_ID = "KY-2099-001"
TEST_PAPER_TITLE = "TEST_PAPER_接口自动化测试论文"


def _cleanup():
    with Session(engine) as s:
        s.query(ResearchPaper).filter(ResearchPaper.title == TEST_PAPER_TITLE).delete(synchronize_session=False)
        s.query(ResearchProject).filter(ResearchProject.project_id == TEST_PROJECT_ID).delete(synchronize_session=False)
        s.commit()


@pytest.fixture(scope="module")
def client():
    _cleanup()
    app = get_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c
    _cleanup()


def _login(client, username="admin", password="admin123"):
    r = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.get_json()
    data = r.get_json()["data"]
    return {"AUTH-TOKEN": data["token"]}, data


def _project_payload(**overrides):
    payload = {
        "project_id": TEST_PROJECT_ID,
        "project_name": "接口测试科研项目",
        "category": "省部级",
        "leader": "zhangsan",
        "start_date": "2026-01-01",
        "end_date": "2026-12-31",
        "budget": 12.5,
        "status": "进行中",
    }
    payload.update(overrides)
    return payload


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.get_json()["data"]["status"] == "up"


def test_login_and_jwt(client):
    r = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
    assert r.status_code == 400
    assert "错误" in r.get_json()["msg"]

    headers, data = _login(client)
    assert data["token"]
    assert "project:add" in data["permissions"]
    assert len(data["menus"]) >= 4

    r = client.get("/api/v1/auth/profile", headers=headers)
    assert r.status_code == 200
    assert r.get_json()["data"]["username"] == "admin"

    # 未携带 token -> 401
    assert client.get("/api/v1/projects").status_code == 401
    # 伪造 token -> 401
    assert client.get("/api/v1/projects", headers={"AUTH-TOKEN": "bad.token.value"}).status_code == 401


def test_project_validation(client):
    headers, _ = _login(client)
    r = client.post("/api/v1/projects", headers=headers, json=_project_payload(project_id="BAD"))
    assert r.status_code == 400
    assert "project_id" in r.get_json()["msg"]

    r = client.post(
        "/api/v1/projects",
        headers=headers,
        json=_project_payload(project_id="KY-2099-002", start_date="2026-06-01", end_date="2026-01-01"),
    )
    assert r.status_code == 400
    assert "结束日期" in r.get_json()["msg"]

    r = client.post("/api/v1/projects", headers=headers, json=_project_payload(leader="nobody"))
    assert r.status_code == 400
    assert "负责人" in r.get_json()["msg"]


def test_project_crud(client):
    headers, _ = _login(client)
    r = client.post("/api/v1/projects", headers=headers, json=_project_payload())
    assert r.status_code == 200, r.get_json()
    assert r.get_json()["data"]["projectId"] == TEST_PROJECT_ID

    # 重复编号
    r = client.post("/api/v1/projects", headers=headers, json=_project_payload())
    assert r.status_code == 400
    assert "已存在" in r.get_json()["msg"]

    # 模糊搜索 + 类别/状态筛选
    r = client.get("/api/v1/projects?keyword=接口测试&category=省部级&status=进行中", headers=headers)
    body = r.get_json()["data"]
    assert body["total"] == 1 and body["data"][0]["projectId"] == TEST_PROJECT_ID

    r = client.get("/api/v1/projects?keyword=接口测试&category=国家级", headers=headers)
    assert r.get_json()["data"]["total"] == 0

    # 日期排序
    r = client.get("/api/v1/projects?sortField=startDate&sortOrder=desc&pageSize=100", headers=headers)
    starts = [row["startDate"] for row in r.get_json()["data"]["data"]]
    assert starts == sorted(starts, reverse=True)

    # 详情
    r = client.get(f"/api/v1/projects/{TEST_PROJECT_ID}", headers=headers)
    assert r.status_code == 200
    assert r.get_json()["data"]["papers"] == []

    # 更新
    r = client.put(
        f"/api/v1/projects/{TEST_PROJECT_ID}",
        headers=headers,
        json=_project_payload(project_name="接口测试科研项目（已修改）", status="已结题", budget=20),
    )
    assert r.status_code == 200
    assert r.get_json()["data"]["projectName"].endswith("（已修改）")
    assert r.get_json()["data"]["budget"] == 20.0

    # 上传附件
    r = client.post(
        f"/api/v1/projects/{TEST_PROJECT_ID}/attachment",
        headers=headers,
        data={"file": (io.BytesIO(b"%PDF-1.4 test attachment"), "测试任务书.pdf")},
        content_type="multipart/form-data",
    )
    assert r.status_code == 200, r.get_json()
    attachment = r.get_json()["data"]["attachment"]
    assert attachment.startswith(f"attachments/{TEST_PROJECT_ID}/")
    assert client.get(f"/api/v1/files/{attachment}").status_code == 200

    # 不支持的扩展名
    r = client.post(
        f"/api/v1/projects/{TEST_PROJECT_ID}/attachment",
        headers=headers,
        data={"file": (io.BytesIO(b"bad"), "evil.exe")},
        content_type="multipart/form-data",
    )
    assert r.status_code == 400


def test_paper_flow_and_project_delete_keeps_paper(client):
    headers, _ = _login(client)
    r = client.post(
        "/api/v1/papers",
        headers=headers,
        json={
            "title": TEST_PAPER_TITLE,
            "authors": "张三, 李四",
            "journal": "测试学报",
            "publication_year": 2026,
            "doi": "10.0000/test.2026.001",
            "project_id": TEST_PROJECT_ID,
            "is_representative": True,
        },
    )
    assert r.status_code == 200, r.get_json()
    paper_id = r.get_json()["data"]["paperId"]

    # 项目详情包含关联论文
    r = client.get(f"/api/v1/projects/{TEST_PROJECT_ID}", headers=headers)
    papers = r.get_json()["data"]["papers"]
    assert len(papers) == 1 and papers[0]["paperId"] == paper_id

    # 按项目/类别/状态/代表性/年份筛选
    r = client.get(
        "/api/v1/papers?projectId=KY-2099-001&category=省部级&status=已结题&isRepresentative=true&year=2026",
        headers=headers,
    )
    body = r.get_json()["data"]
    assert body["total"] == 1 and body["data"][0]["title"] == TEST_PAPER_TITLE

    # 不存在的所属项目
    r = client.post(
        "/api/v1/papers",
        headers=headers,
        json={"title": TEST_PAPER_TITLE + "2", "authors": "张三", "project_id": "KY-0000-000"},
    )
    assert r.status_code == 400 and "所属项目" in r.get_json()["msg"]

    # 更新论文
    r = client.put(
        f"/api/v1/papers/{paper_id}",
        headers=headers,
        json={
            "title": TEST_PAPER_TITLE,
            "authors": "张三, 李四, 王五",
            "journal": "测试学报",
            "publication_year": 2026,
            "doi": "10.0000/test.2026.001",
            "project_id": TEST_PROJECT_ID,
            "is_representative": False,
        },
    )
    assert r.status_code == 200 and r.get_json()["data"]["isRepresentative"] is False

    # 删除项目 -> 论文保留，projectId 置空
    r = client.delete(f"/api/v1/projects/{TEST_PROJECT_ID}", headers=headers)
    assert r.status_code == 200
    r = client.get(f"/api/v1/papers/{paper_id}", headers=headers)
    assert r.status_code == 200
    assert r.get_json()["data"]["projectId"] == ""

    # 删除论文
    r = client.delete(f"/api/v1/papers/{paper_id}", headers=headers)
    assert r.status_code == 200


def test_researcher_permissions(client):
    headers, data = _login(client, "zhangsan", "123456")
    assert "admin" not in data["roles"]
    assert "project:delete" not in data["permissions"]
    assert "paper:delete" not in data["permissions"]
    assert data["permissions"].count("project:add") == 1

    # 科研人员可新增项目，但无删除权限
    r = client.post("/api/v1/projects", headers=headers, json=_project_payload())
    assert r.status_code == 200, r.get_json()

    r = client.delete(f"/api/v1/projects/{TEST_PROJECT_ID}", headers=headers)
    assert r.status_code == 403
    # 无权访问操作日志
    r = client.get("/api/v1/logs", headers=headers)
    assert r.status_code == 403

    # 管理员清理
    admin_headers, _ = _login(client)
    assert client.delete(f"/api/v1/projects/{TEST_PROJECT_ID}", headers=admin_headers).status_code == 200


def test_dashboard_and_logs(client):
    headers, _ = _login(client)
    r = client.get("/api/v1/dashboard/overview", headers=headers)
    assert r.status_code == 200
    d = r.get_json()["data"]
    assert d["cards"]["projectTotal"] >= 19
    assert d["cards"]["paperTotal"] >= 36
    assert len(d["paperTrend"]) == 5
    assert len(d["categoryDistribution"]) == 4
    assert len(d["leaderRanking"]) >= 1
    assert 1 <= len(d["recentLogs"]) <= 10
    # 近期动态按时间倒序
    times = [log["createTime"] for log in d["recentLogs"]]
    assert times == sorted(times, reverse=True)

    r = client.get("/api/v1/logs?pageSize=5", headers=headers)
    assert r.status_code == 200
    assert r.get_json()["data"]["total"] >= 1
    assert len(r.get_json()["data"]["data"]) == 5

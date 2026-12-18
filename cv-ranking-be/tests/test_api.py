from __future__ import annotations

JD_TEXT = """Senior Python Backend Engineer

Requirements:
- 3+ years of experience with Python
- Experience with FastAPI and PostgreSQL
- Docker

Nice to have:
- AWS
"""

STRONG_CV = """Nguyen Van A
Backend engineer with 5 years of experience building Python services.
Built REST APIs with FastAPI and PostgreSQL, deployed with Docker on AWS.
"""

WEAK_CV = """Tran Thi B
Graphic designer with 2 years of experience in Photoshop and Illustrator.
"""


def register_user(client, email: str = "hr@example.com") -> str:
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "secret123", "full_name": "HR Tester"},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database_url"] == "sqlite"
    assert body["openai_configured"] is False


def test_register_login_and_me(client):
    token = register_user(client)

    duplicate = client.post(
        "/api/auth/register",
        json={"email": "HR@example.com", "password": "secret123", "full_name": "Again"},
    )
    assert duplicate.status_code == 409

    bad_login = client.post("/api/auth/login", json={"email": "hr@example.com", "password": "wrong"})
    assert bad_login.status_code == 401

    login = client.post("/api/auth/login", json={"email": "hr@example.com", "password": "secret123"})
    assert login.status_code == 200

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "hr@example.com"


def test_protected_routes_require_token(client):
    assert client.get("/api/dashboard").status_code == 401
    assert client.get("/api/analyses", headers={"Authorization": "Bearer not-a-token"}).status_code == 401


def test_heuristic_ranking_is_saved(client):
    token = register_user(client)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/rank",
        headers=headers,
        data={"engine": "heuristic", "analysis_title": "Backend hiring"},
        files=[
            ("jd", ("jd.txt", JD_TEXT.encode(), "text/plain")),
            ("cvs", ("strong.txt", STRONG_CV.encode(), "text/plain")),
            ("cvs", ("weak.txt", WEAK_CV.encode(), "text/plain")),
        ],
    )
    assert response.status_code == 200, response.text
    ranking = response.json()
    assert ranking["engine"] == "heuristic"
    assert len(ranking["candidates"]) == 2
    assert ranking["candidates"][0]["file_name"] == "strong.txt"

    analyses = client.get("/api/analyses", headers=headers).json()
    assert len(analyses) == 1
    assert analyses[0]["title"] == "Backend hiring"

    detail = client.get(f"/api/analyses/{analyses[0]['id']}", headers=headers)
    assert detail.status_code == 200

    dashboard = client.get("/api/dashboard", headers=headers).json()
    assert dashboard["total_analyses"] == 1
    assert dashboard["total_candidates"] == 2
    assert dashboard["total_cvs"] == 2


def test_rank_rejects_unknown_engine(client):
    token = register_user(client)
    response = client.post(
        "/api/rank",
        headers={"Authorization": f"Bearer {token}"},
        data={"engine": "magic"},
        files=[
            ("jd", ("jd.txt", JD_TEXT.encode(), "text/plain")),
            ("cvs", ("strong.txt", STRONG_CV.encode(), "text/plain")),
        ],
    )
    assert response.status_code == 400


def test_openai_engine_requires_api_key(client):
    token = register_user(client)
    response = client.post(
        "/api/rank",
        headers={"Authorization": f"Bearer {token}"},
        data={"engine": "openai"},
        files=[
            ("jd", ("jd.txt", JD_TEXT.encode(), "text/plain")),
            ("cvs", ("strong.txt", STRONG_CV.encode(), "text/plain")),
        ],
    )
    assert response.status_code == 400
    assert "OPENAI_API_KEY" in response.json()["detail"]

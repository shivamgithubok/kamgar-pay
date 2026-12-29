from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.schemas.auth import RegisterRequest
from src.schemas.worker import WorkerCreateRequest
from src.services.auth import register_organization_admin
from src.services.workers import create_worker, list_workers


def test_two_companies_cannot_see_each_others_workers(db_session: Session) -> None:
    sharma = register_organization_admin(
        db_session,
        RegisterRequest(
            organization_name="Sharma Sites",
            organization_code="sharma-sites",
            full_name="Ravi Sharma",
            email="ravi@sharma-sites.com",
            password="password123",
        ),
    )
    patel = register_organization_admin(
        db_session,
        RegisterRequest(
            organization_name="Patel Infra",
            organization_code="patel-infra",
            full_name="Amit Patel",
            email="amit@patel-infra.com",
            password="password123",
        ),
    )

    create_worker(
        db_session,
        organization_id=sharma.organization_id,
        payload=WorkerCreateRequest(
            worker_code="WRK-001",
            name="Suresh Patil",
            daily_wage=Decimal("900.00"),
            joining_date=date(2026, 1, 15),
        ),
    )

    sharma_workers = list_workers(
        db_session,
        organization_id=sharma.organization_id,
        page=1,
        page_size=20,
    )
    patel_workers = list_workers(
        db_session,
        organization_id=patel.organization_id,
        page=1,
        page_size=20,
    )

    assert sharma.organization_id != patel.organization_id
    assert sharma_workers.total == 1
    assert sharma_workers.items[0].name == "Suresh Patil"
    assert patel_workers.total == 0


def test_register_login_and_worker_isolation_via_api(client: TestClient) -> None:
    sharma = client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Sharma Sites",
            "organization_code": "sharma-sites",
            "full_name": "Ravi Sharma",
            "email": "ravi@sharma-sites.com",
            "password": "password123",
        },
    )
    patel = client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Patel Infra",
            "organization_code": "patel-infra",
            "full_name": "Amit Patel",
            "email": "amit@patel-infra.com",
            "password": "password123",
        },
    )
    assert sharma.status_code == 201, sharma.text
    assert patel.status_code == 201, patel.text

    sharma_token = sharma.json()["access_token"]
    patel_token = patel.json()["access_token"]
    assert sharma.json()["user"]["organization_id"] != patel.json()["user"]["organization_id"]

    created = client.post(
        "/api/v1/workers",
        headers={"Authorization": f"Bearer {sharma_token}"},
        json={
            "worker_code": "WRK-001",
            "name": "Suresh Patil",
            "daily_wage": "900.00",
            "joining_date": "2026-01-15",
        },
    )
    assert created.status_code == 201, created.text

    sharma_list = client.get("/api/v1/workers", headers={"Authorization": f"Bearer {sharma_token}"})
    patel_list = client.get("/api/v1/workers", headers={"Authorization": f"Bearer {patel_token}"})
    assert sharma_list.status_code == 200
    assert patel_list.status_code == 200
    assert sharma_list.json()["total"] == 1
    assert sharma_list.json()["items"][0]["name"] == "Suresh Patil"
    assert patel_list.json()["total"] == 0

    login = client.post(
        "/api/v1/auth/login",
        json={
            "organization_code": "sharma-sites",
            "email": "ravi@sharma-sites.com",
            "password": "password123",
        },
    )
    assert login.status_code == 200
    assert login.json()["user"]["email"] == "ravi@sharma-sites.com"

    wrong_org = client.post(
        "/api/v1/auth/login",
        json={
            "organization_code": "patel-infra",
            "email": "ravi@sharma-sites.com",
            "password": "password123",
        },
    )
    assert wrong_org.status_code == 401

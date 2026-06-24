# pytest unit tests

from fastapi.testclient import TestClient
from app.main import app

client=TestClient(app)


# test register customer

def test_register_customer():
    response=client.post(
        "/auth/register",
        json={
            "name":"Test User",
            "email":"testuser@gmail.com",
            "password":"Test@123"
        }
    )
    assert response.status_code in [200,201]


# test login customer

def test_login_customer():
    response=client.post(
        "/auth/login",
        json={
            "email":"testuser@gmail.com",
            "password":"Test@123"
        }
    )
    assert response.status_code==200
    assert "access_token" in response.json()


# helper function

def get_customer_token():
    response=client.post(
        "/auth/login",
        json={
            "email":"testuser@gmail.com",
            "password":"Test@123"
        }
    )
    return response.json()["access_token"]


# helper admin token

def get_admin_token():
    response=client.post(
        "/auth/login",
        json={
            "email":"admin@gmail.com",
            "password":"Admin@123"
        }
    )
    return response.json()["access_token"]


# create complaint

def test_create_complaint():
    token=get_customer_token()

    response=client.post(
        "/complaints/",
        headers={"Authorization":f"Bearer {token}"},
        json={
            "title":"Internet Issue",
            "description":"Internet not working",
            "category":"Network",
            "priority":"HIGH"
        }
    )

    assert response.status_code in [200,201]


# get complaints

def test_get_complaints():
    token=get_customer_token()

    response=client.get(
        "/complaints/",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# get complaint by id

def test_get_complaint_by_id():
    token=get_customer_token()

    response=client.get(
        "/complaints/1",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code in [200,404]


# get users

def test_get_users():
    token=get_admin_token()

    response=client.get(
        "/auth/users",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# get agents

def test_get_agents():
    token=get_admin_token()

    response=client.get(
        "/auth/agents",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# assign ticket

def test_assign_ticket():
    token=get_admin_token()

    response=client.post(
        "/tickets/1/assign/2",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code in [200,201,404]


# get tickets

def test_get_tickets():
    token=get_admin_token()

    response=client.get(
        "/tickets/",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# add resolution

def test_add_resolution():
    token=get_admin_token()

    response=client.post(
        "/tickets/1/resolution",
        headers={"Authorization":f"Bearer {token}"},
        json={
            "resolution_note":"Issue resolved successfully"
        }
    )

    assert response.status_code in [200,201,404]


# ticket history

def test_ticket_history():
    token=get_admin_token()

    response=client.get(
        "/tickets/1/history",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code in [200,404]


# overdue report

def test_overdue_report():
    token=get_admin_token()

    response=client.get(
        "/reports/overdue-tickets",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# sla compliance report

def test_sla_compliance_report():
    token=get_admin_token()

    response=client.get(
        "/reports/sla-compliance",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# dashboard report

def test_dashboard_report():
    token=get_admin_token()

    response=client.get(
        "/reports/dashboard",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200


# workload report

def test_agent_workload_report():
    token=get_admin_token()

    response=client.get(
        "/reports/agent-workload",
        headers={"Authorization":f"Bearer {token}"}
    )

    assert response.status_code==200
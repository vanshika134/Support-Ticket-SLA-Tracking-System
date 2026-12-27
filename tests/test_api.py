
def create_sample_ticket(client, headers):
    response = client.post(
        "/api/tickets",
        headers=headers,
        json={
            "title": "Test laptop issue",
            "description": "Laptop is not starting properly.",
            "category": "Hardware",
            "priority": "High"
        }
    )
    return response


def test_login_success(client, test_users):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "employee@test.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client, test_users):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "employee@test.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_employee_can_create_ticket(
    client, test_users, auth_headers
):
    headers = auth_headers("employee@test.com")

    response = create_sample_ticket(client, headers)

    assert response.status_code == 201
    assert response.json()["title"] == "Test laptop issue"
    assert response.json()["status"] == "Open"


def test_employee_cannot_view_another_employees_ticket(
    client, test_users, auth_headers
):
    employee_headers = auth_headers("employee@test.com")
    other_headers = auth_headers("other@test.com")

    create_response = create_sample_ticket(
        client, employee_headers
    )

    ticket_id = create_response.json()["id"]

    response = client.get(
        f"/api/tickets/{ticket_id}",
        headers=other_headers
    )

    assert response.status_code == 403


def test_admin_can_assign_ticket_to_agent(
    client, test_users, auth_headers
):
    employee_headers = auth_headers("employee@test.com")
    admin_headers = auth_headers("admin@test.com")

    create_response = create_sample_ticket(
        client, employee_headers
    )

    ticket_id = create_response.json()["id"]

    agent = test_users["Support Agent_agent@test.com"]

    response = client.patch(
        f"/api/tickets/{ticket_id}/assign",
        params={"agent_id": agent.id},
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["assigned_agent_id"] == agent.id
    assert response.json()["status"] == "Assigned"


def test_agent_can_comment_on_assigned_ticket(
    client, test_users, auth_headers
):
    employee_headers = auth_headers("employee@test.com")
    admin_headers = auth_headers("admin@test.com")
    agent_headers = auth_headers("agent@test.com")

    create_response = create_sample_ticket(
        client, employee_headers
    )

    ticket_id = create_response.json()["id"]
    agent = test_users["Support Agent_agent@test.com"]

    assign_response = client.patch(
        f"/api/tickets/{ticket_id}/assign",
        params={"agent_id": agent.id},
        headers=admin_headers
    )

    assert assign_response.status_code == 200

    response = client.post(
        f"/api/tickets/{ticket_id}/comments",
        headers=agent_headers,
        json={"content": "I am investigating this issue."}
    )

    assert response.status_code == 201
    assert response.json()["content"] == "I am investigating this issue."


def test_agent_can_update_ticket_status(
    client, test_users, auth_headers
):
    employee_headers = auth_headers("employee@test.com")
    admin_headers = auth_headers("admin@test.com")
    agent_headers = auth_headers("agent@test.com")

    create_response = create_sample_ticket(
        client, employee_headers
    )

    ticket_id = create_response.json()["id"]
    agent = test_users["Support Agent_agent@test.com"]

    client.patch(
        f"/api/tickets/{ticket_id}/assign",
        params={"agent_id": agent.id},
        headers=admin_headers
    )

    response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=agent_headers,
        json={"status": "In Progress"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "In Progress"


def test_employee_can_close_resolved_ticket(
    client, test_users, auth_headers
):
    employee_headers = auth_headers("employee@test.com")
    admin_headers = auth_headers("admin@test.com")
    agent_headers = auth_headers("agent@test.com")

    create_response = create_sample_ticket(
        client, employee_headers
    )

    ticket_id = create_response.json()["id"]
    agent = test_users["Support Agent_agent@test.com"]

    client.patch(
        f"/api/tickets/{ticket_id}/assign",
        params={"agent_id": agent.id},
        headers=admin_headers
    )

    progress_response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=agent_headers,
        json={"status": "In Progress"}
    )
    assert progress_response.status_code == 200

    resolved_response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=agent_headers,
        json={"status": "Resolved"}
    )
    assert resolved_response.status_code == 200

    close_response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=employee_headers,
        json={"status": "Closed"}
    )

    assert close_response.status_code == 200
    assert close_response.json()["status"] == "Closed"

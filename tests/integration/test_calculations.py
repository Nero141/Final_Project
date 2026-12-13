from app.models.calculation import Calculation

def test_create_calculation(client, auth_headers):

    response = client.post(
        "/calculations/",
        json={
            "operation": "add",
            "inputs": [5, 10, 15]
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    assert response.json()["result"] == 30


def test_browse_calculations(client, auth_headers):

    client.post(
        "/calculations/",
        json={
            "operation": "add",
            "inputs": [5, 10]
        },
        headers=auth_headers
    )

    response = client.get(
        "/calculations/",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["result"] == 15


def test_read_calculation(client, auth_headers):

    created = client.post(
        "/calculations/",
        json={
            "operation": "multiply",
            "inputs": [2, 3, 4]
        },
        headers=auth_headers
    )

    calculation_id = created.json()["id"]

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["result"] == 24


def test_update_calculation(client, auth_headers):

    created = client.post(
        "/calculations/",
        json={
            "operation": "add",
            "inputs": [5, 10]
        },
        headers=auth_headers
    )

    calculation_id = created.json()["id"]

    response = client.put(
        f"/calculations/{calculation_id}",
        json={
            "operation": "multiply",
            "inputs": [5, 10]
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["operation"] == "multiply"
    assert response.json()["result"] == 50


def test_delete_calculation(client, auth_headers):

    created = client.post(
        "/calculations/",
        json={
            "operation": "add",
            "inputs": [5, 10]
        },
        headers=auth_headers
    )

    calculation_id = created.json()["id"]

    response = client.delete(
        f"/calculations/{calculation_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=auth_headers
    )

    assert response.status_code == 404


def test_division_by_zero(client, auth_headers):

    response = client.post(
        "/calculations/",
        json={
            "operation": "divide",
            "inputs": [10, 0]
        },
        headers=auth_headers
    )

    assert response.status_code == 400


def test_invalid_inputs(client, auth_headers):

    response = client.post(
        "/calculations/",
        json={
            "operation": "add",
            "inputs": [5]
        },
        headers=auth_headers
    )

    assert response.status_code == 422


def test_unauthenticated_request(client):

    response = client.get("/calculations/")

    assert response.status_code == 401

def test_calculation_database_persistence(
    client,
    auth_headers,
    db_session
):

    response = client.post(
        "/calculations/",
        json={
            "operation": "subtract",
            "inputs": [20, 5, 3]
        },
        headers=auth_headers
    )

    assert response.status_code == 201

    calculation_id = response.json()["id"]

    db_session.expire_all()

    calculation = db_session.get(
        Calculation,
        calculation_id
    )

    assert calculation is not None
    assert calculation.operation == "subtract"
    assert calculation.inputs == [20, 5, 3]
    assert calculation.result == 12


def test_calculation_ownership(client, auth_headers):

    # Create a calculation as the first user

    created = client.post(
        "/calculations/",
        json={
            "operation": "add",
            "inputs": [10, 20]
        },
        headers=auth_headers
    )

    assert created.status_code == 201

    calculation_id = created.json()["id"]

    # Register a second user

    response = client.post(
        "/users/register",
        json={
            "first_name": "Second",
            "last_name": "User",
            "username": "seconduser",
            "email": "seconduser@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 201

    # Authenticate the second user

    response = client.post(
        "/users/login",
        data={
            "username": "seconduser",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 200

    second_headers = {
        "Authorization":
            f"Bearer {response.json()['access_token']}"
    }

    # Second user cannot browse first user's calculations

    response = client.get(
        "/calculations/",
        headers=second_headers
    )

    assert response.status_code == 200
    assert response.json() == []

    # Second user cannot read the calculation

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=second_headers
    )

    assert response.status_code == 404

    # Second user cannot edit the calculation

    response = client.put(
        f"/calculations/{calculation_id}",
        json={
            "operation": "multiply",
            "inputs": [10, 20]
        },
        headers=second_headers
    )

    assert response.status_code == 404

    # Second user cannot delete the calculation

    response = client.delete(
        f"/calculations/{calculation_id}",
        headers=second_headers
    )

    assert response.status_code == 404

    # Original owner still has access

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["result"] == 30
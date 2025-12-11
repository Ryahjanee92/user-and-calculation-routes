import pytest
import requests
from uuid import uuid4
from datetime import datetime, timezone


def _parse_datetime(dt_str: str) -> datetime:
    if dt_str.endswith('Z'):
        dt_str = dt_str.replace('Z', '+00:00')
    return datetime.fromisoformat(dt_str)


def register_and_login(base_url: str, user_data: dict) -> dict:
    reg_url = f"{base_url}/users/register"
    login_url = f"{base_url}/users/login"

    reg_response = requests.post(reg_url, json=user_data)
    assert reg_response.status_code == 201, f"User registration failed: {reg_response.text}"

    login_payload = {
        "username": user_data["username"],
        "password": user_data["password"]
    }
    login_response = requests.post(login_url, json=login_payload)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    return login_response.json()


@pytest.fixture
def base_url(fastapi_server: str) -> str:
    return fastapi_server.rstrip("/")


def test_users_register_and_login_and_calculation_crud(base_url: str):
    user_data = {
        "first_name": "API",
        "last_name": "Tester",
        "email": f"api.tester.{uuid4()}@example.com",
        "username": f"api_tester_{uuid4()}",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!"
    }

    token_data = register_and_login(base_url, user_data)
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create calculation
    create_url = f"{base_url}/calculations"
    payload = {"type": "multiplication", "inputs": [2, 3]}
    r = requests.post(create_url, json=payload, headers=headers)
    assert r.status_code == 201, f"Create calculation failed: {r.text}"
    calc = r.json()
    calc_id = calc["id"]
    assert calc["result"] == 6

    # Get calculation
    get_url = f"{base_url}/calculations/{calc_id}"
    r = requests.get(get_url, headers=headers)
    assert r.status_code == 200, f"Get calculation failed: {r.text}"

    # Update calculation
    update_url = get_url
    update_payload = {"inputs": [10, 2]}
    r = requests.put(update_url, json=update_payload, headers=headers)
    assert r.status_code == 200, f"Update failed: {r.text}"
    updated = r.json()
    assert updated["result"] == 20

    # Delete calculation
    r = requests.delete(get_url, headers=headers)
    assert r.status_code == 204, f"Delete failed: {r.text}"

    # Confirm deletion
    r = requests.get(get_url, headers=headers)
    assert r.status_code == 404

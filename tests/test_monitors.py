import pytest


@pytest.fixture
def monitor(client, auth_headers):
    """Monitor that belongs to the first user."""
    data = {"name": "Example", "url": "https://example.com/"}
    return client.post("/monitors", json=data, headers=auth_headers).json()


def test_list_only_own_monitors(client, monitor, auth_headers, other_auth_headers):
    """Each user lists only their own monitors."""
    own_list = client.get("/monitors", headers=auth_headers)
    other_list = client.get("/monitors", headers=other_auth_headers)

    assert own_list.json() == [monitor]
    assert other_list.json() == []


def test_get_other_users_monitor(client, monitor, auth_headers, other_auth_headers):
    """Another user's monitor looks like it doesn't exist."""
    url = f"/monitors/{monitor['id']}"

    assert client.get(url, headers=other_auth_headers).status_code == 404
    assert client.get(url, headers=auth_headers).json() == monitor


def test_update_other_users_monitor(client, monitor, auth_headers, other_auth_headers):
    """Another user's monitor can't be changed."""
    url = f"/monitors/{monitor['id']}"
    response = client.patch(url, json={"name": "Hacked"}, headers=other_auth_headers)

    assert response.status_code == 404
    assert client.get(url, headers=auth_headers).json() == monitor


def test_delete_other_users_monitor(client, monitor, auth_headers, other_auth_headers):
    """Another user's monitor can't be deleted."""
    url = f"/monitors/{monitor['id']}"
    response = client.delete(url, headers=other_auth_headers)

    assert response.status_code == 404
    assert client.get(url, headers=auth_headers).json() == monitor

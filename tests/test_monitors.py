import pytest


@pytest.fixture
def monitor(client, auth_headers):
    """Monitor that belongs to the first user."""
    data = {"name": "Example", "url": "https://example.com/"}
    return client.post("/monitors", json=data, headers=auth_headers).json()


def test_create_monitor(client, auth_headers):
    """A new monitor is returned with its details."""
    data = {"name": "Example", "url": "https://example.com/"}
    response = client.post("/monitors", json=data, headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["name"] == data["name"]
    assert response.json()["url"] == data["url"]


@pytest.mark.parametrize(
    "changes",
    [
        {"name": ""},
        {"name": "a" * 256},
        {"name": "a\x00b"},
        {"url": "not-a-url"},
        {"url": "ftp://example.com/"},
        {"url": "https://example.com/".ljust(2049, "a")},
        {"url": "https://example.com/" + "\u05d0" * 400},
    ],
    ids=[
        "empty name",
        "name too long",
        "NUL in name",
        "not a URL",
        "not HTTP",
        "URL too long",
        "encoded URL too long",
    ],
)
def test_create_monitor_invalid_input(client, auth_headers, changes):
    """Invalid monitor data is rejected."""
    data = {"name": "Example", "url": "https://example.com/"} | changes
    response = client.post("/monitors", json=data, headers=auth_headers)

    assert response.status_code == 422


def test_update_monitor(client, monitor, auth_headers):
    """PATCH changes only the fields that were sent."""
    url = f"/monitors/{monitor['id']}"
    response = client.patch(url, json={"name": "New name"}, headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {**monitor, "name": "New name"}
    assert client.get(url, headers=auth_headers).json() == response.json()


def test_update_monitor_url(client, monitor, auth_headers):
    """PATCH can change the URL and keep the name."""
    url = f"/monitors/{monitor['id']}"
    changes = {"url": "https://example.org/"}
    response = client.patch(url, json=changes, headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == {**monitor, **changes}
    assert client.get(url, headers=auth_headers).json() == response.json()


def test_update_monitor_null_fields(client, monitor, auth_headers):
    """Fields sent as null keep their value."""
    url = f"/monitors/{monitor['id']}"
    changes = {"name": None, "url": None}
    response = client.patch(url, json=changes, headers=auth_headers)

    assert response.status_code == 200
    assert client.get(url, headers=auth_headers).json() == monitor


@pytest.mark.parametrize(
    "changes",
    [
        {"name": ""},
        {"name": "a" * 256},
        {"name": "a\x00b"},
        {"url": "not-a-url"},
        {"url": "https://example.com/".ljust(2049, "a")},
    ],
    ids=["empty name", "name too long", "NUL in name", "not a URL", "URL too long"],
)
def test_update_monitor_invalid_input(client, monitor, auth_headers, changes):
    """Invalid changes are rejected and the monitor stays the same."""
    url = f"/monitors/{monitor['id']}"
    response = client.patch(url, json=changes, headers=auth_headers)

    assert response.status_code == 422
    assert client.get(url, headers=auth_headers).json() == monitor


def test_delete_monitor(client, monitor, auth_headers):
    """A deleted monitor no longer exists."""
    url = f"/monitors/{monitor['id']}"

    assert client.delete(url, headers=auth_headers).status_code == 204
    assert client.get(url, headers=auth_headers).status_code == 404


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_monitor_id_out_of_range(client, auth_headers, method):
    """An id too large for the database is rejected."""
    url = f"/monitors/{2**31}"
    response = client.request(method, url, json={}, headers=auth_headers)

    assert response.status_code == 422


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


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/monitors"),
        ("GET", "/monitors"),
        ("GET", "/monitors/1"),
        ("PATCH", "/monitors/1"),
        ("DELETE", "/monitors/1"),
    ],
)
def test_monitors_require_token(client, method, path):
    """Every monitor endpoint rejects a request without a token."""
    response = client.request(method, path)

    assert response.status_code == 401

import pytest
from rest_controller import app

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_action_center_success(client):
    payload = {"branch": "Delhi", "mode": "app"}
    response = client.post('/api/action_center', json=payload)
    assert response.status_code == 200

    data = response.get_json()
    assert isinstance(data, list) or isinstance(data, dict)  # Could be list of issues or dict with message

    if isinstance(data, list):
        # If list, verify keys in its first element (category, count, examples)
        if len(data) > 0:
            first = data[0]
            for key in ("Category", "Count", "Examples"):
                assert key in first
            assert isinstance(first["Count"], int)
            assert isinstance(first["Examples"], list)
    else:
        # If dict (message scenario), it should have 'message' and 'data' keys
        assert "message" in data
        assert "data" in data
        assert isinstance(data["data"], list)

def test_action_center_no_negative_reviews(client):
    # Use a branch/mode unlikely to have negative reviews to test empty data response
    payload = {"branch": "NonExistentBranch", "mode": "app"}
    response = client.post('/api/action_center', json=payload)
    assert response.status_code == 200

    data = response.get_json()
    assert isinstance(data, dict)
    assert "message" in data
    assert "No negative reviews found" in data["message"]
    assert data["data"] == []

def test_action_center_missing_parameters(client):
    # Send empty payload or missing fields
    response = client.post('/api/action_center', json={})
    # Current implementation may respond or error; adjust expected behavior accordingly.
    assert response.status_code == 500 or response.status_code == 400
    data = response.get_json()
    assert "error" in data or "message" in data
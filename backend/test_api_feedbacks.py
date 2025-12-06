import pytest
from rest_controller import app

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_feedback_list_success(client):
    response = client.get('/api/feedback/list')
    assert response.status_code == 200

    data = response.get_json()
    assert isinstance(data, list)
    if len(data) > 0:
        # Check fields in the first feedback record
        first_entry = data[0]
        expected_fields = ["Review_Text", "Category", "Cluster"]
        for field in expected_fields:
            assert field in first_entry

            
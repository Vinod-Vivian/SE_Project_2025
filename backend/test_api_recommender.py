import pytest
from rest_controller import app

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_recommender_empty_review_text(client):
    # Explicit empty string
    response = client.post('/api/recommender', json={"review_text": ""})
    assert response.status_code == 200

    data = response.get_json()
    assert data["Original_Review"] == ""

def test_recommender_valid_review(client):
    review_payload = {
        "review_text": "App design looks okay but needs faster performance on older phones."
    }
    response = client.post('/api/recommender', json=review_payload)
    assert response.status_code == 200

    data = response.get_json()
    expected_keys = [
        "Original_Review", "Detected_Sentiment", "Detected_Intent",
        "Intent_Confidence", "Empathy_Message", "Recommended_Action"
    ]
    for key in expected_keys:
        assert key in data

    assert data["Original_Review"] == review_payload["review_text"]
    assert data["Detected_Sentiment"] in {"POSITIVE", "NEGATIVE", "NEUTRAL"}
    assert isinstance(data["Intent_Confidence"], (float, int))
    assert isinstance(data["Empathy_Message"], str)
    assert isinstance(data["Recommended_Action"], str)

def test_recommender_missing_review_text(client):
    # Empty JSON or missing "review_text" field
    response = client.post('/api/recommender', json={})
    assert response.status_code == 200  # Assuming your code returns 200 but with default output

    data = response.get_json()
    assert "Original_Review" in data
    assert data["Original_Review"] == ""  # Default empty string from your code's .get with default ""

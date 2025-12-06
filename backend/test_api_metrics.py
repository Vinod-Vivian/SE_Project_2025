import pytest
from rest_controller import app

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_dashboard_metrics_success(client):
    # Call the API which uses banking_app_reviews_sentiment.csv internally
    response = client.get('/api/dashboard/metrics', headers={"Authorization": "Bearer {jwt_token}"})
    # Replace <valid_token> with a valid JWT token or mock token as per your auth setup

    assert response.status_code == 200
    data = response.get_json()

    # Check presence of core keys
    assert "Total_Reviews" in data
    assert "Positive_Reviews" in data
    assert "Negative_Reviews" in data
    assert "Metrics" in data

    metrics = data["Metrics"]
    expected_metric_keys = [
        "Net_Promoter_Score_NPS", "Customer_Satisfaction_Score_CSAT",
        "Customer_Service_Satisfaction_CSS", "Mobile_App_Rating_MAR",
        "Customer_Effort_Score_CES", "Customer_Churn_Rate_CCR"
    ]
    for key in expected_metric_keys:
        assert key in metrics
        # All scoring metrics should be float or int
        assert isinstance(metrics[key], (float, int))

def test_dashboard_metrics_unauthorized(client):
    # Call without token or with invalid token
    response = client.get('/api/dashboard/metrics')
    assert response.status_code == 401
    json_data = response.get_json()
    assert "message" in json_data

def test_dashboard_metrics_invalid_token(client):
    response = client.get('/api/dashboard/metrics', headers={"Authorization": "Bearer invalidtoken"})
    assert response.status_code == 401
    json_data = response.get_json()
    assert "message" in json_data

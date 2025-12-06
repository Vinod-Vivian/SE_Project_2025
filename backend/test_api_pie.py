import pytest
from rest_controller import app 

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_dashboard_pie_invalid_csv(client):
    # CSV path to a non-existent file to simulate failure
    import page_2_sentiment_summary_table_to_json as sentiment_module
    sentiment_module.generate_sentiment_summary.__defaults__ = ("invalid_file.csv",)

    response = client.get('/api/dashboard/pie')
    assert response.status_code == 500
    json_data = response.get_json()
    assert "error" in json_data


def test_dashboard_pie_with_csv(client):
    # Call the API which internally uses banking_app_reviews_sentiment.csv
    response = client.get('/api/dashboard/pie')
    assert response.status_code == 200

    data = response.get_json()
    # Check expected keys in response JSON structure
    assert "Total_Reviews" in data
    assert "Sentiment_Summary" in data
    assert "Positive" in data["Sentiment_Summary"]
    assert "Negative" in data["Sentiment_Summary"]

    # Validate data types for counts and percentages
    assert isinstance(data["Total_Reviews"], int)
    assert isinstance(data["Sentiment_Summary"]["Positive"]["Count"], int)
    assert isinstance(data["Sentiment_Summary"]["Negative"]["Count"], int)
    assert isinstance(data["Sentiment_Summary"]["Positive"]["Percentage"], float)
    assert isinstance(data["Sentiment_Summary"]["Negative"]["Percentage"], float)

    # Ensure percentages between 0-100 etc.
    assert data["Total_Reviews"] >= 0
    assert 0.0 <= data["Sentiment_Summary"]["Positive"]["Percentage"] <= 100.0
    assert 0.0 <= data["Sentiment_Summary"]["Negative"]["Percentage"] <= 100.0
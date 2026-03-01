import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from sqlalchemy.orm import Session

from catalog_sync.main import app
from catalog_sync.database import get_db

client = TestClient(app)

# Override get_db to return a mock session
def override_get_db():
    try:
        db = MagicMock(spec=Session)
        yield db
    finally:
        pass

app.dependency_overrides[get_db] = override_get_db

@patch("catalog_sync.main.Orchestrator")
def test_sync_seller_exception_handling(mock_orchestrator_class):
    # Setup mock to raise an exception with a specific internal detail
    mock_orchestrator_instance = MagicMock()
    mock_orchestrator_class.return_value = mock_orchestrator_instance

    internal_error_message = "Sensitive database connection string: user:pass@localhost:5432/db"
    mock_orchestrator_instance.run_sync.side_effect = Exception(internal_error_message)

    # Make the request
    response = client.post("/sync/BearingsDirect")

    # Verify status code
    assert response.status_code == 500

    # Verify the response JSON does NOT contain the sensitive internal message
    response_data = response.json()
    assert "detail" in response_data
    assert response_data["detail"] == "An internal server error occurred."
    assert internal_error_message not in str(response_data)

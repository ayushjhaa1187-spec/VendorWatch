import pytest
from unittest.mock import MagicMock
from datetime import datetime

from app.models import RiskEvent
from app.risk_engine import calculate_risk_score

def create_mock_event(category, severity):
    event = RiskEvent(
        vendor_id="v1",
        category=category,
        severity=severity
    )
    return event

def test_calculate_risk_score_no_events():
    """Test behavior when the vendor has no risk events."""
    db_mock = MagicMock()

    # Configure mock chain correctly
    db_mock.query.return_value.filter.return_value.all.return_value = []

    result = calculate_risk_score("v1", db_mock)

    assert result["score"] == 0
    assert result["component_scores"]["security"] == 0
    assert result["component_scores"]["operational"] == 0
    assert result["component_scores"]["compliance"] == 0
    assert result["component_scores"]["legal"] == 0
    assert result["component_scores"]["governance"] == 0
    assert isinstance(result["calculated_at"], datetime)

    # Verify the correct arguments were passed to the mock chain
    db_mock.query.assert_called_once_with(RiskEvent)

def test_calculate_risk_score_severity_impacts():
    """Test that all severity levels translate to the correct impact scores."""
    db_mock = MagicMock()

    # Severity 5 -> 50, 4 -> 30, 3 -> 15, 2 -> 5, 1 -> 5
    db_mock.query.return_value.filter.return_value.all.return_value = [
        create_mock_event("SECURITY", 5), # 50
        create_mock_event("OPERATIONAL", 4), # 30
        create_mock_event("COMPLIANCE", 3), # 15
        create_mock_event("LEGAL", 2), # 5
        create_mock_event("GOVERNANCE", 1) # 5
    ]

    result = calculate_risk_score("v1", db_mock)

    # 50 + 30 + 15 + 5 + 5 = 105, which gets capped at 100
    assert result["score"] == 100
    assert result["component_scores"]["security"] == 50
    assert result["component_scores"]["operational"] == 30
    assert result["component_scores"]["compliance"] == 15
    assert result["component_scores"]["legal"] == 5
    assert result["component_scores"]["governance"] == 5

def test_calculate_risk_score_component_cap():
    """Test that individual component scores are capped at 100."""
    db_mock = MagicMock()

    db_mock.query.return_value.filter.return_value.all.return_value = [
        create_mock_event("SECURITY", 5), # 50
        create_mock_event("SECURITY", 5), # 50
        create_mock_event("SECURITY", 5)  # 50 -> total security 150 -> capped at 100
    ]

    result = calculate_risk_score("v1", db_mock)

    assert result["score"] == 100 # Capped at 100
    assert result["component_scores"]["security"] == 100 # Capped at 100

def test_calculate_risk_score_multiple_categories():
    """Test calculation across different categories without reaching the cap."""
    db_mock = MagicMock()

    db_mock.query.return_value.filter.return_value.all.return_value = [
        create_mock_event("SECURITY", 4), # 30
        create_mock_event("OPERATIONAL", 2), # 5
        create_mock_event("COMPLIANCE", 3), # 15
    ]

    result = calculate_risk_score("v1", db_mock)

    assert result["score"] == 50 # 30 + 5 + 15 = 50
    assert result["component_scores"]["security"] == 30
    assert result["component_scores"]["operational"] == 5
    assert result["component_scores"]["compliance"] == 15
    assert result["component_scores"]["legal"] == 0
    assert result["component_scores"]["governance"] == 0

def test_calculate_risk_score_unrecognized_category():
    """Test that an unrecognized category adds to total score but not components."""
    db_mock = MagicMock()

    db_mock.query.return_value.filter.return_value.all.return_value = [
        create_mock_event("UNKNOWN", 4), # 30
    ]

    result = calculate_risk_score("v1", db_mock)

    assert result["score"] == 30
    assert result["component_scores"]["security"] == 0
    assert result["component_scores"]["operational"] == 0
    assert result["component_scores"]["compliance"] == 0
    assert result["component_scores"]["legal"] == 0
    assert result["component_scores"]["governance"] == 0

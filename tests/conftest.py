"""
Pytest configuration and fixtures for FastAPI tests.

This module provides fixtures that set up isolated test environments
for each test using the AAA (Arrange-Act-Assert) pattern.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def activities_data():
    """
    Fixture: Arrange
    
    Provides a fresh copy of test activity data for each test.
    This ensures test isolation - no test can affect another.
    """
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        }
    }


@pytest.fixture
def client(activities_data, monkeypatch):
    """
    Fixture: Arrange
    
    Provides a TestClient with fresh, isolated activity data.
    Uses monkeypatch to inject test data into the app.
    
    Args:
        activities_data: Fresh test data from activities_data fixture
        monkeypatch: pytest's monkeypatch fixture for safe patching
        
    Returns:
        TestClient: FastAPI test client ready for API calls
    """
    # Inject test data into app's activities dictionary
    monkeypatch.setattr("src.app.activities", activities_data)
    
    # Return TestClient with the app
    return TestClient(app)

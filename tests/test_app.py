"""
Tests for Mergington High School Activities API using the AAA pattern.
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset activities to a known state before each test."""
    original = {
        name: {**details, "participants": list(details["participants"])}
        for name, details in activities.items()
    }
    yield
    activities.clear()
    activities.update(original)


client = TestClient(app)


class TestGetActivities:
    def test_get_activities_returns_ok(self):
        # Arrange (nothing to set up)
        # Act
        response = client.get("/activities")
        # Assert
        assert response.status_code == 200

    def test_get_activities_returns_dict(self):
        # Arrange (nothing to set up)
        # Act
        response = client.get("/activities")
        # Assert
        assert isinstance(response.json(), dict)

    def test_get_activities_contains_chess_club(self):
        # Arrange (nothing to set up)
        # Act
        response = client.get("/activities")
        # Assert
        assert "Chess Club" in response.json()


class TestSignupForActivity:
    def test_signup_success(self):
        # Arrange
        email = "newstudent@mergington.edu"
        activity = "Chess Club"
        # Act
        response = client.post(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]

    def test_signup_adds_student_to_participants(self):
        # Arrange
        email = "newstudent@mergington.edu"
        activity = "Chess Club"
        # Act
        client.post(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert email in activities[activity]["participants"]

    def test_signup_duplicate_raises_400(self):
        # Arrange
        email = "michael@mergington.edu"
        activity = "Chess Club"
        # Act
        response = client.post(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_nonexistent_activity_raises_404(self):
        # Arrange
        email = "newstudent@mergington.edu"
        activity = "Nonexistent Activity"
        # Act
        response = client.post(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]


class TestUnregisterFromActivity:
    def test_unregister_success(self):
        # Arrange
        email = "michael@mergington.edu"
        activity = "Chess Club"
        # Act
        response = client.delete(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]

    def test_unregister_removes_student_from_participants(self):
        # Arrange
        email = "michael@mergington.edu"
        activity = "Chess Club"
        # Act
        client.delete(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert email not in activities[activity]["participants"]

    def test_unregister_student_not_signed_up_raises_400(self):
        # Arrange
        email = "notregistered@mergington.edu"
        activity = "Chess Club"
        # Act
        response = client.delete(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"]

    def test_unregister_nonexistent_activity_raises_404(self):
        # Arrange
        email = "michael@mergington.edu"
        activity = "Nonexistent Activity"
        # Act
        response = client.delete(f"/activities/{activity}/signup?email={email}")
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

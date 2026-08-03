"""
FastAPI Backend Tests

Tests for the Mergington High School Activities API using pytest.
All tests follow the AAA (Arrange-Act-Assert) pattern.

Test Coverage:
- GET / (root redirect)
- GET /activities (retrieve all activities)
- POST /activities/{activity_name}/signup (register student)
- POST /activities/{activity_name}/unregister (deregister student)
"""

import pytest
from fastapi.testclient import TestClient


class TestRootEndpoint:
    """Tests for GET / endpoint"""
    
    def test_root_redirects_to_index_html(self, client):
        """
        Test that root path redirects to /static/index.html
        
        Arrange: Client fixture provides test app
        Act: Make GET request to root
        Assert: Status code is 307 (temporary redirect) and Location header is set
        """
        # Arrange: client fixture ready
        
        # Act: Request root endpoint with follow_redirects=False to capture redirect
        response = client.get("/", follow_redirects=False)
        
        # Assert: Check redirect status and location
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"


class TestGetActivitiesEndpoint:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client):
        """
        Test that GET /activities returns all available activities
        
        Arrange: Client with 3 test activities (Chess Club, Programming Class, Gym Class)
        Act: Make GET request to /activities
        Assert: Response contains all 3 activities
        """
        # Arrange: client fixture provides app with test activities
        
        # Act: Fetch all activities
        response = client.get("/activities")
        
        # Assert: Verify response
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) == 3
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities
    
    def test_get_activities_response_schema(self, client):
        """
        Test that activity objects have the correct schema
        
        Arrange: Client with test data
        Act: Fetch activities
        Assert: Each activity has required keys: description, schedule, max_participants, participants
        """
        # Arrange: client fixture ready
        
        # Act: Get activities
        response = client.get("/activities")
        activities = response.json()
        
        # Assert: Verify schema for each activity
        for activity_name, activity_details in activities.items():
            assert isinstance(activity_details, dict), f"{activity_name} should be a dict"
            assert "description" in activity_details, f"{activity_name} missing 'description'"
            assert "schedule" in activity_details, f"{activity_name} missing 'schedule'"
            assert "max_participants" in activity_details, f"{activity_name} missing 'max_participants'"
            assert "participants" in activity_details, f"{activity_name} missing 'participants'"
            assert isinstance(activity_details["participants"], list), f"{activity_name} participants should be a list"
    
    def test_get_activities_returns_correct_participant_count(self, client):
        """
        Test that participant counts match actual data
        
        Arrange: Client with Chess Club (2 participants) and Gym Class (2 participants)
        Act: Fetch activities
        Assert: Chess Club has 2 participants, Gym Class has 2 participants
        """
        # Arrange: client fixture ready
        
        # Act: Get activities
        response = client.get("/activities")
        activities = response.json()
        
        # Assert: Verify participant counts
        assert len(activities["Chess Club"]["participants"]) == 2
        assert len(activities["Gym Class"]["participants"]) == 2
        assert len(activities["Programming Class"]["participants"]) == 2


class TestSignupEndpoint:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_new_participant_success(self, client):
        """
        Test successful signup for a new participant
        
        Arrange: Client with Chess Club activity (2 existing participants)
        Act: Sign up new_student@mergington.edu for Chess Club
        Assert: Status 200, response message correct, participant added to list
        """
        # Arrange: client fixture ready, Chess Club has 2 participants
        initial_count = len(client.get("/activities").json()["Chess Club"]["participants"])
        
        # Act: Sign up new participant
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "new_student@mergington.edu"}
        )
        
        # Assert: Verify signup succeeded
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "new_student@mergington.edu" in data["message"]
        
        # Verify participant was added to activity
        activities = client.get("/activities").json()
        assert len(activities["Chess Club"]["participants"]) == initial_count + 1
        assert "new_student@mergington.edu" in activities["Chess Club"]["participants"]
    
    def test_signup_duplicate_participant_fails(self, client):
        """
        Test that duplicate signup is rejected
        
        Arrange: Client with Chess Club, michael@mergington.edu already signed up
        Act: Try to sign up michael@mergington.edu again
        Assert: Status 400, error message about already signed up
        """
        # Arrange: client fixture ready, michael@mergington.edu is in Chess Club
        
        # Act: Attempt duplicate signup
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "michael@mergington.edu"}
        )
        
        # Assert: Verify duplicate signup is rejected
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already signed up" in data["detail"].lower()
    
    def test_signup_invalid_activity_fails(self, client):
        """
        Test that signup for non-existent activity fails
        
        Arrange: Client with test activities (Chess Club, Programming Class, Gym Class)
        Act: Try to sign up for "Nonexistent Club"
        Assert: Status 404, error message about activity not found
        """
        # Arrange: client fixture ready, only 3 activities exist
        
        # Act: Try to sign up for non-existent activity
        response = client.post(
            "/activities/Nonexistent Club/signup",
            params={"email": "student@mergington.edu"}
        )
        
        # Assert: Verify 404 error
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()
    
    def test_signup_response_message_format(self, client):
        """
        Test that signup response message has correct format
        
        Arrange: Client with Programming Class
        Act: Sign up test_student@mergington.edu
        Assert: Message follows format: "Signed up {email} for {activity}"
        """
        # Arrange: client fixture ready
        
        # Act: Sign up new participant
        response = client.post(
            "/activities/Programming Class/signup",
            params={"email": "test_student@mergington.edu"}
        )
        
        # Assert: Verify message format
        data = response.json()
        assert response.status_code == 200
        assert "Signed up test_student@mergington.edu for Programming Class" in data["message"]


class TestUnregisterEndpoint:
    """Tests for POST /activities/{activity_name}/unregister endpoint"""
    
    def test_unregister_existing_participant_success(self, client):
        """
        Test successful unregistration of existing participant
        
        Arrange: Client with Chess Club, michael@mergington.edu enrolled
        Act: Unregister michael@mergington.edu from Chess Club
        Assert: Status 200, response message correct, participant removed from list
        """
        # Arrange: client fixture ready, michael@mergington.edu is in Chess Club
        initial_count = len(client.get("/activities").json()["Chess Club"]["participants"])
        
        # Act: Unregister participant
        response = client.post(
            "/activities/Chess Club/unregister",
            params={"email": "michael@mergington.edu"}
        )
        
        # Assert: Verify unregistration succeeded
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "michael@mergington.edu" in data["message"]
        
        # Verify participant was removed from activity
        activities = client.get("/activities").json()
        assert len(activities["Chess Club"]["participants"]) == initial_count - 1
        assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]
    
    def test_unregister_non_enrolled_participant_fails(self, client):
        """
        Test that unregistering non-enrolled participant fails
        
        Arrange: Client with Gym Class, random_student@mergington.edu NOT enrolled
        Act: Try to unregister random_student@mergington.edu from Gym Class
        Assert: Status 400, error message about not being signed up
        """
        # Arrange: client fixture ready, random_student@mergington.edu is not enrolled
        
        # Act: Try to unregister non-enrolled participant
        response = client.post(
            "/activities/Gym Class/unregister",
            params={"email": "random_student@mergington.edu"}
        )
        
        # Assert: Verify 400 error
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "not signed up" in data["detail"].lower()
    
    def test_unregister_invalid_activity_fails(self, client):
        """
        Test that unregister from non-existent activity fails
        
        Arrange: Client with test activities
        Act: Try to unregister from "Nonexistent Club"
        Assert: Status 404, error message about activity not found
        """
        # Arrange: client fixture ready
        
        # Act: Try to unregister from non-existent activity
        response = client.post(
            "/activities/Nonexistent Club/unregister",
            params={"email": "student@mergington.edu"}
        )
        
        # Assert: Verify 404 error
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()
    
    def test_unregister_response_message_format(self, client):
        """
        Test that unregister response message has correct format
        
        Arrange: Client with Gym Class, john@mergington.edu enrolled
        Act: Unregister john@mergington.edu
        Assert: Message follows format: "Unregistered {email} from {activity}"
        """
        # Arrange: client fixture ready, john@mergington.edu is in Gym Class
        
        # Act: Unregister participant
        response = client.post(
            "/activities/Gym Class/unregister",
            params={"email": "john@mergington.edu"}
        )
        
        # Assert: Verify message format
        data = response.json()
        assert response.status_code == 200
        assert "Unregistered john@mergington.edu from Gym Class" in data["message"]


class TestIntegration:
    """Integration tests combining multiple endpoints"""
    
    def test_signup_then_unregister_integration(self, client):
        """
        Test complete signup and unregister flow
        
        Arrange: Client with Programming Class
        Act: 1) Sign up new student, 2) Verify they're enrolled, 3) Unregister, 4) Verify removed
        Assert: Each step succeeds with correct data
        """
        # Arrange: client fixture ready
        activity_name = "Programming Class"
        email = "integration_test@mergington.edu"
        
        # Act & Assert: Step 1 - Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert signup_response.status_code == 200
        
        # Act & Assert: Step 2 - Verify enrolled
        activities = client.get("/activities").json()
        assert email in activities[activity_name]["participants"]
        
        # Act & Assert: Step 3 - Unregister
        unregister_response = client.post(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        assert unregister_response.status_code == 200
        
        # Act & Assert: Step 4 - Verify removed
        activities = client.get("/activities").json()
        assert email not in activities[activity_name]["participants"]

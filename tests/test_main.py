# ============================================================
# Automated tests for the Student Management API (run with Pytest)
# ------------------------------------------------------------
# There is one test for each endpoint. Each test calls the
# endpoint and checks the answer is correct.
#
# Jenkins runs these tests on every push (stage 2 of the pipeline).
#   - All tests pass  -> the pipeline continues (build, push, deploy)
#   - Any test fails  -> the pipeline STOPS, nothing is deployed,
#                        and the old version keeps running
#
# "assert" means: this must be true, otherwise the test fails.
# Status code 200 means: "OK, the request worked".
# ============================================================

from fastapi.testclient import TestClient
from app.main import app

# TestClient is a "pretend browser". It sends requests to our app
# directly in Python, without starting a real web server.
client = TestClient(app)


# Test 1: the home endpoint "/"
# Checks the app answers OK and says it is "running".
def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


# Test 2: the health endpoint "/health"
# Checks the health check works, because Kubernetes depends on it.
def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# Test 3: the students endpoint "/students"
# Checks the answer is OK and the number of students is correct.
# IMPORTANT: when you add or remove a student in app/main.py,
# change both numbers below to the new total, or this test fails.
def test_students_endpoint():
    response = client.get("/students")

    assert response.status_code == 200
    assert response.json()["total"] == 5
    assert len(response.json()["students"]) == 5

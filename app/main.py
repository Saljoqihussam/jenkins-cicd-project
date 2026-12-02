# ============================================================
# Student Management API
# ------------------------------------------------------------
# This is our sample application. It is a small REST API
# written with FastAPI (a Python framework for building APIs).
#
# It has 3 endpoints (addresses you can open in a browser):
#   GET /          -> welcome message, shows the app is running
#   GET /health    -> "healthy", used by Kubernetes to check the app is alive
#   GET /students  -> the list of students and the total
#
# The Jenkins pipeline tests this app, packs it into a Docker
# image, and deploys it to Kubernetes.
# ============================================================

from fastapi import FastAPI

# Create the app. The title, description and version are shown
# on the automatic documentation page (open /docs in the browser).
app = FastAPI(
    title="Student Management API",
    description="A sample API for our Jenkins CI/CD project",
    version="1.0.0"
)

# Our data: a simple list of students kept in memory.
# (A real app would use a database. A list is enough for this project.)
# In the demo we add a new student here, push the code,
# and the pipeline puts the change live automatically.
students = [
    {"id": 1, "name": "Ali", "department": "Computer Science"},
    {"id": 2, "name": "Ahmed", "department": "Software Engineering"},
    {"id": 3, "name": "Sara", "department": "Artificial Intelligence"},
    {"id": 4, "name": "Hussam", "department": "DevOps"},
    {"id": 5, "name": "Hamza", "department": "DevOps"}
]


# Endpoint 1: GET /
# "@app.get('/')" means: when someone opens "/", run this function
# and send back what it returns (FastAPI turns it into JSON).
@app.get("/")
def home():
    return {
        "message": "Welcome to Student Management API - v2",
        "status": "running"
    }


# Endpoint 2: GET /health
# A health check. Kubernetes calls this every few seconds.
# If it answers "healthy", Kubernetes sends visitors to this copy.
# If it stops answering, Kubernetes restarts the copy.
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Endpoint 3: GET /students
# Returns how many students there are and the full list.
@app.get("/students")
def get_students():
    return {
        "total": len(students),   # len() counts the items in the list
        "students": students
    }

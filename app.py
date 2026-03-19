"""
Task Manager API - Flask Application
Lab 4: Ensuring Security and Compliance in Cloud Software Development

Endpoints:
  POST   /tasks          - Create a new task
  GET    /tasks          - Retrieve all tasks
  DELETE /tasks/<id>     - Delete a task by ID

-------------------------------------------------------------
HOW TO RUN LOCALLY (without Docker):
-------------------------------------------------------------
1. Install dependencies:
     pip install -r requirements.txt

2. Run the app:
     python app.py

3. API available at: http://localhost:5000

-------------------------------------------------------------
HOW TO RUN WITH DOCKER:
-------------------------------------------------------------
1. Build the image:
     docker build -t task-manager-api .

2. Run the container:
     docker run -d -p 5000:5000 --name task-manager task-manager-api

3. API available at: http://localhost:5000

4. Stop/remove:
     docker stop task-manager && docker rm task-manager

-------------------------------------------------------------
TESTING WITH CURL:
-------------------------------------------------------------
# POST - Create a task
curl -X POST http://localhost:5000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Buy groceries"}'

# GET - Retrieve all tasks
curl http://localhost:5000/tasks

# DELETE - Delete task with ID 1
curl -X DELETE http://localhost:5000/tasks/1
-------------------------------------------------------------
"""

from flask import Flask, request, jsonify
import json, os
from azure.storage.blob import BlobServiceClient

app = Flask(__name__)

CONN_STR  = os.environ.get("AZURE_STORAGE_CONNECTION_STRING", "DefaultEndpointsProtocol=https;AccountName=lab4tmsa2;AccountKey=MVI7bYiHgMLXCMaTWzEnviBQRtcWsmssHegcayWxXJhT4SiCAF/IqJo+A67MtnOv4O7DJcq1E03S+AStcLfrBA==;EndpointSuffix=core.windows.net")
CONTAINER = os.environ.get("AZURE_STORAGE_CONTAINER_NAME", "tasks")
BLOB_NAME = "tasks.json"

def load_tasks():
    client = BlobServiceClient.from_connection_string(CONN_STR)
    blob   = client.get_blob_client(container=CONTAINER, blob=BLOB_NAME)
    try:
        data = blob.download_blob().readall()
        return json.loads(data)
    except Exception:
        return []

def save_tasks(task_list):
    client = BlobServiceClient.from_connection_string(CONN_STR)
    blob   = client.get_blob_client(container=CONTAINER, blob=BLOB_NAME)
    blob.upload_blob(json.dumps(task_list), overwrite=True)


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "status": "running",
        "message": "Task Manager API is up",
        "endpoints": {
            "POST /tasks": "Create a new task",
            "GET /tasks": "Retrieve all tasks",
            "DELETE /tasks/<id>": "Delete a task by ID",
        }
    }), 200


@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "Missing required field: 'title'"}), 400

    task_list = load_tasks()
    next_id = max([t["id"] for t in task_list], default=0) + 1
    task = {
        "id": next_id,
        "title": data["title"],
        "completed": data.get("completed", False),
    }
    task_list.append(task)
    save_tasks(task_list)
    return jsonify(task), 201


@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(load_tasks()), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task_list = load_tasks()
    task_to_delete = next((t for t in task_list if t["id"] == task_id), None)
    if task_to_delete is None:
        return jsonify({"error": f"Task with id {task_id} not found"}), 404
    task_list = [t for t in task_list if t["id"] != task_id]
    save_tasks(task_list)
    return jsonify({
        "message": f"Task {task_id} deleted successfully",
        "task": task_to_delete
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
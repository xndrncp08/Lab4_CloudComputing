import logging
import json
import os
import azure.functions as func
from azure.storage.blob import BlobServiceClient

app = func.FunctionApp()

@app.timer_trigger(schedule="0 */1 * * * *", arg_name="mytimer", run_on_startup=True)
def NotifyTasks(mytimer: func.TimerRequest) -> None:
    conn   = os.environ.get("AZURE_STORAGE_CONNECTION_STRING", "DefaultEndpointsProtocol=https;AccountName=lab4tmsa2;AccountKey=MVI7bYiHgMLXCMaTWzEnviBQRtcWsmssHegcayWxXJhT4SiCAF/IqJo+A67MtnOv4O7DJcq1E03S+AStcLfrBA==;EndpointSuffix=core.windows.net")
    cont   = os.environ.get("AZURE_STORAGE_CONTAINER_NAME", "tasks")
    client = BlobServiceClient.from_connection_string(conn)
    blob   = client.get_blob_client(container=cont, blob="tasks.json")
    try:
        data  = blob.download_blob().readall()
        tasks = json.loads(data)
        logging.info(f"[NotifyTasks] Found {len(tasks)} task(s):")
        for t in tasks:
            logging.info(f"  -> [{t['id']}] {t['title']} | done={t['completed']}")
    except Exception as e:
        logging.error(f"[NotifyTasks] Error: {e}")
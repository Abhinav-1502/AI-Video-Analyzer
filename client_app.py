from dotenv import load_dotenv
import os
from celery import Celery

load_dotenv()
SUBMISSION_ID = 2


app = Celery('video_analyzer', broker="pyamqp://edura:edura@localhost//")


def trigger_analysis(submission_id: int):
    # This sends a message to RabbitMQ identifying the task by its string name
    result = app.send_task("tasks.analyze_submission", args=[submission_id])
    print(f"Task Queued! ID: {result.id}")
    return result.id

if __name__ == "__main__":
    trigger_analysis(SUBMISSION_ID)
    print("Task triggered! You can monitor the worker logs to see the progress.")
# AI Video Analyzer Client Instructions

This guide explains how to initiate a video analysis task from a client application.

## 1. Prerequisites
Ensure you have the following installed in your client environment:
```bash
pip install celery python-dotenv
```

## 2. Configuration (`.env`)
Based on where your client is running, configure the `CELERY_BROKER_URL`:

### Scenario A: Client is on the SAME system as Worker
```env
CELERY_BROKER_URL=pyamqp://edura:edura@localhost//
```

### Scenario B: Client is on the LOCAL NETWORK
1. Find the local IP of the machine running RabbitMQ (e.g., `192.168.1.15`).
2. Set the URL using that IP:
```env
CELERY_BROKER_URL=pyamqp://edura:edura@192.168.1.15//
```

## 3. Initiating Analysis

### Option 1: Trigger via Remote Task (Recommended for other services)
Use this if you don't want to import the `worker.py` code into your client.

```python
import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

# Setup Celery client
app = Celery('video_analyzer', broker=os.getenv("CELERY_BROKER_URL"))

def trigger_analysis(submission_id: int):
    # This sends a message to RabbitMQ identifying the task by its string name
    result = app.send_task("tasks.analyze_submission", args=[submission_id])
    print(f"Task Queued! ID: {result.id}")
    return result.id
```

### Option 2: Trigger via Direct Import
Use this if your client is in the same codebase as the worker.

```python
from worker import analyze_submission

def trigger_analysis(submission_id: int):
    # Trigger the task directly
    task = analyze_submission.delay(submission_id)
    print(f"Task Queued! ID: {task.id}")
    return task.id
```

## 4. Monitoring
- **Worker Logs**: You can see the progress in the `docker-compose` output of the machine running the worker.
- **RabbitMQ Management**: Access `http://<RABBITMQ_IP>:15672` (Login: `edura` / `edura`) to monitor queues.

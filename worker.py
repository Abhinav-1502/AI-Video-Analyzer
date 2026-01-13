import os
from celery import Celery
from dotenv import load_dotenv
from services.analysis_service import AnalysisService

load_dotenv()

# Configure Celery
broker_url = os.getenv("CELERY_BROKER_URL")
app = Celery("video_analyzer", broker=broker_url)

# Instantiate service inside the worker scope or globally if stateless
analysis_service = AnalysisService()

@app.task(name="tasks.analyze_submission")
def analyze_submission(submission_id):
    try:
        result = analysis_service.process_submission(submission_id)
        return result
    except Exception as e:
        print(f"Task failed for submission {submission_id}: {str(e)}")
        return {"status": "error", "message": str(e)}

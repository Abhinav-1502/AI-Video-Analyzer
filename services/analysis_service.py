import os
import time
import json
import google.generativeai as genai
from gemini_client import GeminiClient
from data_layer_client import DataLayerClient

class AnalysisService:
    def __init__(self):
        self.gemini_client = GeminiClient()
        self.data_client = DataLayerClient()

    def process_submission(self, submission_id):
        """
        Coordinates the full submission analysis workflow:
        1. Fetch submission details -> get homework_id, student_id, video filename
        2. Fetch homework details -> get template filename
        3. Generate rubric from template
        4. Analyze video
        5. Consolidate into Grade object and post
        """
        print(f"--- Starting Analysis Service for Submission ID: {submission_id} ---")
        
        # 1. Get Submission Details
        submission_data = self.data_client.get_submission(submission_id)
        if not submission_data:
            raise ValueError(f"Submission {submission_id} not found in Data Layer")
        
        hw_id = submission_data.get("homework_id")
        student_id = submission_data.get("student_id")
        submission_video = submission_data.get("submission_video")

        # 2. Get Homework Details
        homework_data = self.data_client.get_homework(hw_id)
        if not homework_data:
            raise ValueError(f"Homework {hw_id} for submission {submission_id} not found")
        
        ref_document = homework_data.get("ref_document")

        # 3. Download Files from Data Layer
        print(f"Downloading files... Ref: {ref_document}, Video: {submission_video}")
        # Assuming filenames might be paths in the DB, we just need the basename or the full string as appropriate for the API.
        # The prompt implies 'doc_file_name' and 'submission_file_name'.
        
        # Ensure filenames are just names (or trust the API handles paths)
        # Using the values from DB directly.
        
        try:
             REF_FILE_PATH = self.data_client.get_document(ref_document)
             VIDEO_FILE_PATH = self.data_client.get_submission_video(submission_video)
        except Exception as e:
             raise RuntimeError(f"Failed to download files: {e}")

        if not os.path.exists(REF_FILE_PATH):
            raise FileNotFoundError(f"Template not found after download: {REF_FILE_PATH}")
        if not os.path.exists(VIDEO_FILE_PATH):
            raise FileNotFoundError(f"Video not found after download: {VIDEO_FILE_PATH}")

        # 4. Generate Rubric
        print("Step 1: Uploading template...")
        doc_file = genai.upload_file(path=REF_FILE_PATH)
        while doc_file.state.name == "PROCESSING":
            time.sleep(2)
            doc_file = genai.get_file(doc_file.name)

        print("Step 2: Generating rubric via Gemini...")
        rubric = self.gemini_client.generate_from_file([
            doc_file,
            "Analyze the requirements in the reference presentation and generate a simple grading rubric for a 5th standard student (100 marks total)."
        ])

        # 5. Analyze Video
        print("Step 3: Uploading video submission...")
        video_file = genai.upload_file(path=VIDEO_FILE_PATH)
        while video_file.state.name == "PROCESSING":
            time.sleep(2)
            video_file = genai.get_file(video_file.name)

        print("Step 4: Generating grade report via Gemini...")
        report = self.gemini_client.generate_from_file([
            video_file,
            rubric,
            """Analyze the video and generate a detailed grade report for 100 marks.
            Since you're grading a 5th standard student, the report should be simple and easy to understand.
            and be lenient in grading.
            Extract student speech in bullet points.
            Include total marks and a JSON block at the end with: 
            {"Total Marks": X, "Fluency": X, "Grammar": X, "Vocabulary": X, "Articulation": X}
            """
        ])

        # 6. Consolidate and Submit Grade
        print("Step 5: Consolidating result and submitting final grade...")
        
        total_marks = 0
        metrics = {"Fluency": 0, "Grammar": 0, "Vocabulary": 0, "Articulation": 0}
        
        try:
            # Extract JSON metrics from report
            json_start = report.rfind('{')
            json_end = report.rfind('}') + 1
            if json_start != -1 and json_end != -1:
                extracted_metrics = json.loads(report[json_start:json_end])
                total_marks = extracted_metrics.get("Total Marks", 0)
                # Filter metrics to match schema
                for key in metrics.keys():
                    metrics[key] = extracted_metrics.get(key, 0)
        except Exception as e:
            print(f"Warning: Could not parse metrics for DB update: {e}")

        grade_payload = {
            "submission_id": submission_id,
            "student_id": student_id,
            "grade_rubrics": rubric,
            "grade_report": report,
            "total_marks": total_marks,
            **metrics
        }

        result = self.data_client.submit_grade(grade_payload)
        
        print(f"Analysis complete for submission {submission_id}. Result posted.")
        return {"status": "success", "submission_id": submission_id, "api_response": result}

import os
import requests
from dotenv import load_dotenv

load_dotenv()

class DataLayerClient:
    def __init__(self):
        self.base_url = os.getenv("DATA_LAYER_API_URL", "http://localhost:8080")
        self.api_key = os.getenv("DATA_LAYER_API_KEY")

    def _get_headers(self):
        return {
            "Content-Type": "application/json",
            "X-API-KEY": self.api_key
        }

    def get_submission(self, submission_id):
        """Retrieves details of a specific submission."""
        url = f"{self.base_url}/api/submissions/{submission_id}"
        try:
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching submission {submission_id}: {e}")
            return None

    def get_homework(self, homework_id):
        """Retrieves details of a specific homework."""
        url = f"{self.base_url}/api/hw/{homework_id}"
        try:
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching homework {homework_id}: {e}")
            return None

    def submit_grade(self, grade_payload: dict):
        """
        Submits the final grade object to the database.
        Payload should match GradeSchema.
        """
        url = f"{self.base_url}/api/grading"
        try:
            response = requests.post(url, json=grade_payload, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error submitting final grade: {e}")
            return None

    # Legacy methods (can be kept or removed if no longer used)
    def update_rubric(self, homework_id, rubric):
        url = f"{self.base_url}/api/grading/{homework_id}"
        payload = {"rubric": rubric}
        try:
            response = requests.post(url, json=payload, headers=self._get_headers())
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error updating rubric: {e}")
            return None

    def download_file(self, endpoint_path, file_name, destination_folder):
        """Helper to download a file from a URL to a local path."""
        url = f"{self.base_url}{endpoint_path}/{file_name}"
        output_path = os.path.join(destination_folder, file_name)
        
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            print(f"Downloading from {url} to {output_path}...")
            with requests.get(url, stream=True, headers=self._get_headers()) as r:
                r.raise_for_status()
                with open(output_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            return output_path
        except requests.exceptions.RequestException as e:
            print(f"Error downloading file from {url}: {e}")
            raise

    def get_document(self, file_name):
        return self.download_file("/static/template", file_name, "data/downloads/templates")

    def get_submission_video(self, file_name):
        return self.download_file("/static/submission", file_name, "data/downloads/videos")
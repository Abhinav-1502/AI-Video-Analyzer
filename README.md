# AI Video Analyzer

An asynchronous video analysis service that uses Google's Gemini AI to evaluate student homework submissions. The system automatically generates rubrics from assignment templates, analyzes video submissions against those rubrics, and generates detailed grading reports.

## 🚀 Features

- **Asynchronous Processing**: Uses Celery and RabbitMQ to handle video analysis tasks in the background.
- **AI-Powered Grading**: Leverages Google's Gemini 1.5 Pro (or compatible models) for multimodal analysis (text + video).
- **Automated Rubric Generation**: Dynamically creates grading rubrics based on assignment reference documents.
- **Detailed Feedback**: Generates student-friendly reports with breakdown of marks for Fluency, Grammar, Vocabulary, and Articulation.
- **Modular Architecture**: Separated concerns between the task queue, analysis service, and data layer interactions.

## 🏗 Architecture

The system consists of the following components:

1.  **Client**: Initiates an analysis task (e.g., `client_app.py` or an external service).
2.  **Message Broker (RabbitMQ)**: Queues the analysis tasks.
3.  **Worker**: A Celery worker that consumes tasks from the queue.
4.  **Analysis Service**: The core logic that orchestrates the workflow.
    - Fetches data from the **Data Layer API**.
    - interacting with **Gemini API** for rubric generation and video analysis.
    - Submits final grades back to the **Data Layer API**.

## 🛠 Prerequisites

- **Docker** and **Docker Compose** (recommended for running the worker/broker).
- **Python 3.9+** (if running locally without Docker).
- **Google Gemini API Key**.
- Access to the **Data Layer API** (backend service storing submissions/homework).

## ⚙️ Configuration

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/your-repo/AI-Video-Analyzer.git
    cd AI-Video-Analyzer
    ```

2.  **Create a `.env` file**:
    Copy the example or create a new `.env` file in the root directory:
    ```bash
    cp .env.example .env  # If .env.example exists, otherwise create .env
    ```

3.  **Configure Environment Variables**:
    Fill in your `.env` file with the following:

    | Variable | Description | Default / Example |
    | :--- | :--- | :--- |
    | `CELERY_BROKER_URL` | RabbitMQ connection URL | `pyamqp://user:password@localhost//` |
    | `GEMINI_API_KEY` | Your Google Gemini API Key | `AIzaSy...` |
    | `GEMINI_MODEL` | Gemini Model to use | `gemini-1.5-pro-latest` |
    | `DATA_LAYER_API_URL`| Base URL for the Data Layer API | `http://host.docker.internal:8080` |
    | `DATA_LAYER_API_KEY`| API Key for the Data Layer | `your-secret-key` |

    > **Note**: If running in Docker, use `rabbitmq` as the host in `CELERY_BROKER_URL` (e.g., `pyamqp://edura:edura@rabbitmq//`).

## 🐳 Running with Docker (Recommended)

To start the RabbitMQ broker and the Celery worker:

```bash
docker-compose up --build
```

- **RabbitMQ Dashboard**: Accessible at `http://localhost:15672` (Default User/Pass: `edura`/`edura`).
- **Worker Logs**: Watch the terminal output to see the worker processing tasks.

## 🏃 Running Locally (Development)

1.  **Create a virtual environment**:
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Start RabbitMQ**:
    (Ensure you have a local RabbitMQ instance running on port 5672).

4.  **Run the Worker**:
    ```bash
    celery -A worker worker --loglevel=info
    ```

## ⚡️ usage

To trigger an analysis task manually for a specific submission ID (e.g., ID `2`):

1.  **Configure Client**:
    Ensure your `client_app.py` or `.env` points to the correct RabbitMQ broker.

2.  **Run the Client**:
    ```bash
    python client_app.py
    ```

    Or, trigger it programmatically from another service:

    ```python
    from celery import Celery
    import os
    
    app = Celery('video_analyzer', broker=os.getenv("CELERY_BROKER_URL"))
    result = app.send_task("tasks.analyze_submission", args=[2])
    print(f"Task ID: {result.id}")
    ```

## 📂 Project Structure

```
AI-Video-Analyzer/
├── Dockerfile              # Docker image definition for the worker
├── docker-compose.yml      # Orchestrates RabbitMQ and Worker services
├── requirements.txt        # Python dependencies
├── worker.py               # Celery application entry point
├── client_app.py           # Script to trigger tasks manually
├── gemini_client.py        # Wrapper for Google Gemini API
├── data_layer_client.py    # Client for fetching/pushing data to backend
├── services/
│   └── analysis_service.py # Core business logic for grading/analysis
└── schemas/                # Pydantic models (if used)
```

## 📄 License

[MIT License](LICENSE)

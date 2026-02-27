
# AI Diagram Generator

This project provides a powerful API to generate professional draw.io diagrams from natural language descriptions. It uses a FastAPI backend powered by a Google Gemini model to interpret requests and produce detailed XML for AWS, GCP, Azure, Kubernetes, and Docker architectures.

---
## ⚠️ Disclaimer

This tool utilizes a Large Language Model (LLM) to identify potential security risks. While it is highly capable, AI can produce false positives or miss complex, multi-file vulnerabilities. This tool is meant to assist developers and security researchers, not to replace professional security audits or dedicated SAST/DAST enterprise software.

---

## Prerequisites

-   Python 3.9+
-   Docker and Docker Compose (Optional, for containerized deployment)
-   A Google Gemini API Key

## ⚙️ Setup and Installation

Follow these steps to set up and run the project locally.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd <your-project-directory>
````

### 2\. Create a Virtual Environment

It's highly recommended to use a virtual environment.

```bash
# Create the environment
python -m venv venv

# Activate it
# On Windows:
# venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate
```

### 3\. Install Dependencies

Install all the required Python packages using the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

### 4\. Configure Environment Variables

The application requires an environment file to manage API keys and application mode.

1.  Create a file named `.env` in the root of the project.
2.  Add your Google Gemini API key to this file.
3.  **To use the API, set `APP_MODE` to `api`**.

<!-- end list -->

```
# .env file

GEMINI_API_KEY=AIzaSy...your...actual...api...key...here
APP_MODE=api
```

## 🚀 Running the API Server

With the environment configured for API mode, run the server using Uvicorn. The `--host 0.0.0.0` flag makes it accessible on your network.

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```


## API Usage

The application exposes a single endpoint for generating diagrams.

### Endpoint: `/api/generate`

  - **Method:** `POST`
  - **Description:** Takes a natural language description and returns the draw.io XML for the corresponding diagram.
  - **Request Body (JSON):**
    ```json
    {
      "description": "Your diagram description here"
    }
    ```
  - **Success Response (200 OK):**
    ```json
    {
      "answer": "Successfully generated a diagram for: 'Your diagram description here'",
      "diagram_xml": "<mxfile>...</mxfile>"
    }
    ```

-----

### Sample Code

Here are examples of how to call the API from the command line using `curl` and from a Python script using the `requests` library.

#### **Curl Example**

```bash
curl -X POST "[http://127.0.0.1:8000/api/generate](http://127.0.0.1:8000/api/generate)" \
-H "Content-Type: application/json" \
-d '{
  "description": "Create an AWS diagram with a VPC containing one public subnet and one private subnet. Place an EC2 instance in the private subnet."
}'
```
## Docker

```
docker-compose up --build -d

docker-compose down --rmi all 
```

git clone https://github.com/intelli-123/AI_Drawio_Gen_API.git

cd ai_flow_gen_1

python -m venv venv (only first time need to run)

source venv/bin/activate

pip install -r requirements.txt

uvicorn app.main:app --host 0.0.0.0  (NOTE:from root dir)


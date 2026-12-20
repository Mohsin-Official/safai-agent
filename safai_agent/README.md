# Safai-Agent 🧹
### AI-Powered Smart Waste Management & Sanitation Complaint System

## 1. Project Overview

Safai-Agent is an AI-powered sanitation complaint management system designed to help users report waste-related problems.

Users can upload an image of a sanitation issue, select their location zone, and optionally provide a description. The AI Engine analyzes the uploaded image and identifies the sanitation issue.

The system also supports:
- AI-based sanitation image classification.
- Waste bin visibility detection.
- Complaint priority assessment.
- Potential sanitation hotspot detection.
- Complaint management through a backend API.
- Complaint storage using Supabase.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Engine | Python, PyTorch, Hugging Face Transformers |
| Image Processing | Pillow |
| AI Model | OpenAI CLIP ViT-Base-Patch32 |
| Database | Supabase |
| Version Control | Git and GitHub |

## 3. System Architecture

The project follows a three-layer architecture:

1. **Frontend:** Streamlit provides the user interface for submitting complaints.
2. **Backend:** FastAPI receives requests, validates data, communicates with the AI Engine and manages database operations.
3. **AI Engine:** Analyzes sanitation images, assigns complaint priorities and detects potential hotspots.

Supabase is used to store complaint records and related information.

## 4. Prerequisites

Before running the project, make sure you have:

- Python 3.10 or a compatible version.
- Git installed.
- A GitHub account.
- Internet connection.
- Access to the project's Supabase credentials.

## 5. Clone the Repository

Open your terminal or command prompt and run:

```bash
git clone https://github.com/Mohsin-Official/safai-agent.git
```

Move into the project directory:

```bash
cd safai-agent
```

## 6. Create a Virtual Environment

Create a virtual environment:

```bash
python -m venv venv
```

Activate it.

**Windows:**

```bash
venv\Scripts\activate
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

## 7. Install Dependencies

Install the frontend dependencies from the root requirements file:

```bash
pip install -r requirements.txt
```

The backend and AI Engine also require their dependencies. Make sure the relevant backend requirements file includes the required packages, including:

```bash
pip install fastapi uvicorn python-multipart
pip install torch transformers pillow
```

Install any additional packages specified by the backend code.

## 8. Environment Variables and API Keys

The project uses environment variables to securely configure database access and service connections.

Create a `.env` file in the appropriate backend configuration directory.

Example:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_key
SUPABASE_ANON_KEY=your_supabase_anon_key
ADMIN_EMAIL=your_admin_email
```

Replace the example values with the actual credentials provided by the project administrator.

**Important:**
- Supabase credentials are required if you want to use the database-connected features.
- Never publish actual API keys or passwords on GitHub.
- Do not upload your `.env` file.
- Use `.env.example` to show the required variable names without exposing real credentials.
- If the application uses additional environment variables, configure those as well.

## 9. Run the Backend

Open a terminal and navigate to the backend directory:

```bash
cd safai_agent/backend
```

Start the FastAPI server:

```bash
uvicorn api.main:app --reload
```

If the server starts successfully, open:

```text
http://127.0.0.1:8000/docs
```

This opens the FastAPI interactive API documentation.

## 10. Run the Frontend

Open a second terminal.

Navigate to the repository root directory and activate the virtual environment if necessary.

Run:

```bash
streamlit run app.py
```

Streamlit will provide a local application URL, usually:

```text
http://localhost:8501
```

Open the URL in your browser to access the application.

Make sure the frontend is configured with the correct backend API URL.

For local development, the backend URL is usually:

```text
http://127.0.0.1:8000
```

## 11. AI Model Information

Safai-Agent uses the Hugging Face model:

`openai/clip-vit-base-patch32`

The model is downloaded when the AI Engine loads it for the first time.

An internet connection is required for the initial model download unless the model is already cached locally.

The model is used for zero-shot image classification to identify sanitation-related image categories.

## 12. Supported Location Zones

The application currently supports three location zones:

- Malir
- Korangi
- Orangi

Users must select one of these zones when submitting a complaint.

## 13. Main Features

### Image Classification
Analyzes uploaded images to identify sanitation-related issues.

### Waste Bin Visibility
Identifies whether a waste bin is visible, partially visible, mostly covered or not visible.

### Priority Assessment
Assigns a priority based on complaint type, submission time and status.

### Hotspot Detection
Identifies potential sanitation hotspots by counting unresolved complaints across supported zones within a defined time period.

## 14. Troubleshooting

**Problem: ModuleNotFoundError**

Install the missing Python package:

```bash
pip install package_name
```

**Problem: Supabase connection error**

Check that your environment variables contain the correct credentials.

**Problem: AI model download error**

Check your internet connection and available storage and memory.

**Problem: FastAPI server does not start**

Verify the backend entry-point path and install the backend dependencies.

**Problem: Frontend cannot connect to backend**

Verify that FastAPI is running and that the frontend is using the correct backend URL.

## 15. Security Notes

- Never commit `.env` files.
- Never expose private database credentials.
- Keep API keys in environment variables or your hosting platform's secrets settings.
- Use appropriate access controls for production deployments.

## 16. Project Deployment

The application has two separate deployment components:

- **Frontend:** Streamlit Community Cloud.
- **Backend and AI Engine:** A compatible Python hosting platform that supports FastAPI, PyTorch and the model's memory requirements.

The frontend communicates with the backend through its deployed API URL.

## 17. Contributors

Developed collaboratively as an AI-powered sanitation and waste management project.

---

**Safai-Agent — Making sanitation reporting smarter through AI.**

# Smart AI Resume Screening System

A complete full-stack AI Resume Screening application that analyzes candidate resumes against job descriptions to provide ATS scoring, skills gap analysis, and keyword density feedback.

## Features
- **Modern Glassmorphism UI**: Beautiful, responsive dashboard with animations and gradients.
- **RESTful API backend**: Powered by Flask and secured with JWT.
- **AI-Powered Analysis**: Uses `SentenceTransformers` (`all-MiniLM-L6-v2`) for semantic ATS scoring and `spaCy` for NER-based skill extraction.
- **Support for PDF and DOCX**: Automatically extracts text from uploaded resumes.
- **Dashboard & Analytics**: Visualize scores using Chart.js.

## Tech Stack
- **Backend**: Python 3, Flask, Flask-SQLAlchemy, PyJWT
- **AI/ML**: `sentence-transformers`, `spacy`, `scikit-learn`
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), Vanilla JS, Chart.js
- **Database**: SQLite (Development)

## Setup Instructions

### 1. Prerequisites
- Python 3.8+ installed
- Visual C++ Build Tools (if on Windows, sometimes required by spacy)

### 2. Install Dependencies
Create a virtual environment and install the required packages:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Download the NLP Model
The application uses spaCy for Named Entity Recognition (NER). You need to download the English language model:
```bash
python -m spacy download en_core_web_md
```

### 4. Run the Application
Start the Flask development server:
```bash
python run.py
```
The application will be accessible at `http://127.0.0.1:5000`.

## Testing the System
1. Open the app in your browser and register a new account.
2. Login to access the dashboard.
3. Open the `sample_data/job_description.txt` file and copy the text into the Job Description field.
4. Drag and drop the `sample_data/test_resume.txt` (or convert to PDF) into the upload zone.
5. Click **Run Analysis** to view the ATS score, extracted skills, missing skills, and suggestions.

## Deployment Steps (Render/AWS)

### Deploying to Render:
1. Push this repository to GitHub.
2. Log into Render.com and create a new **Web Service**.
3. Connect your GitHub repository.
4. Configuration:
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt && python -m spacy download en_core_web_md`
   - **Start Command**: `gunicorn "run:app" -b 0.0.0.0:$PORT`
   - Add a `gunicorn` dependency to `requirements.txt`.
5. Add Environment Variables:
   - `SECRET_KEY`: (Your random secret string)
   - `DATABASE_URL`: Setup a PostgreSQL database on Render and paste the internal DB URL here.

### Deploying to AWS (EC2/Elastic Beanstalk):
- Use Elastic Beanstalk for a Python environment.
- Use an `Application Load Balancer` to manage traffic.
- Point the Database URL configuration to an RDS instance (PostgreSQL).
- Setup S3 for resume file uploads instead of the local filesystem by modifying `app.config['UPLOAD_FOLDER']` logic to use `boto3`.

## Folder Structure
- `/app` - Core Flask application modules
- `/static` - CSS and Javascript
- `/templates` - HTML Jinja templates
- `/sample_data` - Test data for verification

Developed as a demonstration of applying AI algorithms into full-stack architecture.

AI-Powered HR Recruitment Dashboard

A comprehensive Applicant Tracking System (ATS) built with Django that streamlines the hiring process using AI for resume screening and categorization.

🚀 Features

For HR Managers

Dashboard Overview: Visual statistics for active jobs, total candidates, interviews, and hires.

Job Management: Create, edit, and delete job postings.

Applicant Tracking: View candidate lists per job and update their status (Interview, Hired, Rejected).

AI Resume Screening: * Auto-Categorization: AI predicts the job role category (e.g., "Data Science", "Web Development") based on resume content.

Match Scoring: Calculates a percentage match against job requirements.

Skills Analysis: Identifies matched and missing skills.

Manual AI Check: Quick upload feature to test a resume without creating a full application.

For Candidates

Candidate Dashboard: Track application status (Applied, Interviewing, Hired).

Job Search: Browse and apply for open positions.

Profile Management: Upload resume and cover letter.

🛠️ Tech Stack

Backend: Django (Python)

Frontend: HTML5, Tailwind CSS, JavaScript (Fetch API)

AI/ML: Scikit-learn (SVM/Naive Bayes), NLTK, Pandas, NumPy

Text Processing: PyPDF2 (PDF parsing), python-docx (Word parsing)

Database: SQLite (default) / PostgreSQL (production ready)

⚙️ Installation & Setup

Clone the repository

git clone [https://github.com/yourusername/hr-ai-dashboard.git](https://github.com/yourusername/hr-ai-dashboard.git)
cd hr-ai-dashboard


Create a Virtual Environment

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate


Install Dependencies

pip install -r requirements.txt


Database Migrations

python manage.py makemigrations
python manage.py migrate


Create Superuser (Admin)

python manage.py createsuperuser


Run the Server

python manage.py runserver


Access the app at http://127.0.0.1:8000/

🤖 AI Model Setup

Ensure your trained model files (model.pkl, vectorizer.pkl, encoder.pkl) are placed in the prediction/models/ directory (or wherever your utils.py expects them).

📂 Project Structure

jobs/: Core application for job postings and candidate applications.

prediction/: AI logic, including resume parsing and ML inference.

users/: User authentication and role management (HR vs Candidate).

templates/: HTML templates using Tailwind CSS.
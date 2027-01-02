# Hirenode- AI powered job portal

Hirenode is a Django REST Framework backend for a two-sided job portal. Employers can publish job opportunities, review applications, evaluate candidate fit with AI assistance, manage application statuses and schedule interviews. Job seekers can maintain profiles, discover published jobs, apply with a resume and track application progress.

> **Project scope:** This repository contains the backend API. It does not include a frontend application.

## Features

### Employer
- Register an employer account and maintain a recruiter/company profile.
- Create, list, retrieve, update and delete employer-owned job postings.
- Publish job listings for job-seeker discovery.
- View applicants for an employer-owned job and retrieve application details.
- Update application status and maintain status history.
- Schedule, retrieve, update and delete interviews.
- Trigger an AI candidate evaluation for an application and retrieve the saved result.

### Job seeker
- Register and maintain a job-seeker profile.
- Add profile skills from the shared skill catalogue.
- Browse published job listings and view job details.
- Apply to a job with a resume upload and optional cover letter.
- View personal applications and their status history.
- Delete an application only while its status is still `applied`.

### AI-assisted candidate evaluation
- Evaluates the uploaded resume and the Hirenode candidate profile against the job requirements.
- Supports resume files in PDF, DOCX and TXT formats.
- Uses LangGraph to coordinate the evaluation workflow.
- Uses Google Gemini as the primary model provider and Groq as the fallback provider.
- Calculates the overall match score in Python:

  `match_score = (resume_score × 0.70) + (profile_score × 0.30)`

- Returns structured evaluation information, including criteria scores, strengths, skill gaps, experience and education assessments, profile/resume conflicts and a recommendation.
- Evaluation is initiated by an employer for an application. It is decision support, not an automatic hiring decision.

**Resume parsing limitation:** scanned PDFs that contain no extractable text are not processed with OCR.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| Backend framework | Django |
| API framework | Django REST Framework |
| Authentication | DRF Token Authentication |
| Database | PostgreSQL |
| ORM | Django ORM |
| AI workflow | LangGraph |
| Primary AI provider | Google Gemini |
| Fallback AI provider | Groq |
| Resume extraction | pypdf, python-docx, built-in text decoding |
| Email | Django SMTP email backend |
| API testing | Postman (manual API testing) |

## Django application structure

```text
hirenode/
├── accounts/
│   ├── User
│   ├── EmployerProfile
│   ├── JobSeekerProfile
│   └── Skill
│
├── job_management/
│   └── Job
│
├── apply_job_management/
│   └── JobApplication
│
├── job_application_management/
│   ├── ApplicationStatusHistory
│   ├── Interview
│   ├── CandidateAIEvaluation
│   └── ai_matching.py
│
├── hirenode/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
└── manage.py
```

### Application responsibilities

- **`accounts`** — custom user model, role-based registration, employer and job-seeker profiles, skill catalogue, email authentication backend and role permissions.
- **`job_management`** — employer-owned job postings and job lifecycle operations.
- **`apply_job_management`** — job-seeker applications, resume uploads and application retrieval.
- **`job_application_management`** — employer-side applicant review, status history, interviews and AI evaluation. The AI workflow is implemented in `job_application_management/ai_matching.py`; it is not a separate Django app.

## Core data relationships

- `User` has a one-to-one relationship with `EmployerProfile` or `JobSeekerProfile`, according to the user's role.
- `JobSeekerProfile` has a many-to-many relationship with `Skill`.
- `EmployerProfile` has a one-to-many relationship with `Job`.
- `Job` has a many-to-many relationship with `Skill` through `required_skills`.
- `JobApplication` links one `JobSeekerProfile` to one `Job`.
- `JobApplication` has a one-to-many relationship with `ApplicationStatusHistory`.
- `JobApplication` has a one-to-many relationship with `Interview`.
- `JobApplication` has a one-to-one relationship with `CandidateAIEvaluation`.

A database uniqueness constraint prevents the same job seeker from applying to the same job more than once. A separate one-to-one constraint permits one saved AI evaluation per application.

## Setup and installation

### 1. Clone the repository

```bash
git clone https://github.com/iamVishnuP/hirenode.git
cd hirenode
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\\Scripts\\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

The repository currently does not include a `requirements.txt`. Install the project dependencies in the active virtual environment:

```bash
pip install Django djangorestframework psycopg[binary] python-dotenv pypdf python-docx langgraph langchain-google-genai langchain-groq
```

If your PostgreSQL setup uses `psycopg2` rather than Psycopg 3, install the appropriate PostgreSQL driver and configure it for your environment.

### 4. Configure environment variables

Create a `.env` file in the project root, alongside `manage.py`.

```dotenv
SECRET_KEY=replace-with-a-secure-secret-key

DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_supported_groq_model

EMAIL_HOST_USER=your_email_address
EMAIL_HOST_PASSWORD=your_email_app_password
```

Use provider-supported model identifiers and valid API credentials. Keep `.env` private; it is excluded by `.gitignore`. Do not commit API keys, passwords or production secrets.

### 5. Create the PostgreSQL database

Create a PostgreSQL database and user, then set the matching values in `.env`. The application reads the database connection values from `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT`.

### 6. Apply migrations

```bash
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`. The Django admin is available at `/admin/`.

## Authentication

The API uses DRF token authentication. Obtain a token by sending a POST request to:

```http
POST /token/
Content-Type: application/json
```

Request body:

```json
{
  "username": "your_username_or_email",
  "password": "your_password"
}
```

The custom email authentication backend allows the `username` request field to contain either the account username or email address.

For authenticated endpoints, include the token in the request header:

```http
Authorization: Token YOUR_AUTH_TOKEN
```

Registration endpoints are public. Employer and job-seeker operations are protected by role-based permissions. Object-level checks restrict users to records they are allowed to access.

## API endpoints

All paths below are relative to the server root.

### Authentication and accounts

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/token/` | Obtain an authentication token | Public |
| POST | `/employee/signup/` | Register an employer | Public |
| PATCH | `/employees/<id>/` | Update employer profile | Employer owner |
| POST | `/jobseeker/signup/` | Register a job seeker | Public |
| PATCH | `/jobseeker/<id>/` | Update job-seeker profile | Job-seeker owner |
| GET | `/skills/` | List skills | Employer / Job Seeker |
| POST | `/skills/create/` | Add a skill to the catalogue | Employer |

### Employer job management

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/employer/jobs/` | Create a job |
| GET | `/employer/jobs/` | List the authenticated employer's jobs |
| GET | `/employer/jobs/<id>/` | Retrieve an employer-owned job |
| PUT / PATCH | `/employer/jobs/<id>/` | Update an employer-owned job |
| DELETE | `/employer/jobs/<id>/` | Delete an employer-owned job |

### Job discovery and applications

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/jobs/` | List published jobs | Job Seeker |
| GET | `/jobs/<id>/` | Retrieve a published job | Job Seeker |
| POST | `/job/<id>/apply/` | Apply to a job | Job Seeker |
| GET | `/my-applications/` | List own applications | Job Seeker |
| GET | `/my-applications/<id>/` | Retrieve own application and status history | Job Seeker |
| DELETE | `/my-applications/<id>/` | Delete an application while it is still `applied` | Job Seeker |

For application creation, send `multipart/form-data` with a `resume` file and an optional `cover_letter` text field.

### Employer applicant management

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/employer/jobs/<id>/applicants/` | List applicants for an employer-owned job |
| GET | `/employer/applications/<id>/` | Retrieve an application |
| PATCH | `/employer/applications/<id>/status/` | Update application status |
| GET / POST | `/employer/applications/<id>/interviews/` | List or schedule interviews |
| GET / PUT / PATCH / DELETE | `/employer/interviews/<id>/` | Retrieve, update or delete an interview |
| POST | `/employer/applications/<id>/ai-evaluation/` | Trigger AI evaluation |
| GET | `/employer/applications/<id>/ai-evaluation/result/` | Retrieve the saved AI evaluation |

Supported application statuses are `applied`, `under_review`, `shortlisted`, `rejected` and `selected`.

## Main workflows

### Employer workflow

1. Register an employer account and authenticate.
2. Complete the employer profile.
3. Create a job posting and publish it when ready.
4. Review applicants for the employer-owned job.
5. Retrieve an application and optionally trigger its AI evaluation.
6. Schedule or update an interview.
7. Update the application status. Status history is recorded and the candidate is notified by email.

### Job-seeker workflow

1. Register a job-seeker account and authenticate.
2. Complete the profile and select skills from the catalogue.
3. Browse published jobs.
4. Submit an application with a resume and optional cover letter.
5. Retrieve applications and follow status history.
6. Receive email notifications for relevant application and interview events.

## Email notifications

The project is configured to use Gmail SMTP through Django's SMTP email backend. Email events in the current implementation include the job-seeker account invitation, application confirmation, application status changes and interview creation or updates.

SMTP credentials must be configured in `.env`. Email delivery depends on valid provider credentials and SMTP availability.

## Development notes and limitations

- The current settings are development-oriented (`DEBUG = True` and `ALLOWED_HOSTS = []`). Review and harden Django settings before deployment.
- The repository does not currently include a dependency lock file or `requirements.txt`.
- The app `tests.py` files are still Django placeholder files; the documented API workflows have been manually exercised with Postman, but this is not a complete automated test suite.
- Resume text extraction supports PDF, DOCX and TXT; OCR for scanned documents is not implemented.
- AI evaluation is employer-triggered and stored once per application. It is intended to assist human review, not make hiring decisions.
- Uploaded resumes are stored using Django media storage under `media/job_applications/resumes/` in the current configuration. Configure suitable protected storage and access controls for production.
- Configure HTTPS, secure cookies, production `SECRET_KEY`, `ALLOWED_HOSTS`, database credentials, email credentials, media storage and logging before production use.

## Repository

https://github.com/iamVishnuP/hirenode

## License

No license file is currently included in this repository. Add a license before distributing or reusing the project under explicit licensing terms.

AI Interviewer — Product Requirements Document (PRD)
Version: 1.0
Status: Initial specification
Project type: AI-powered, web-based interview practice platform
Backend language: Python
LLM provider: Groq API
Primary interface: Text-based chatbot
1. Product Overview
AI Interviewer is a web application that helps students, fresh graduates, and professionals practise job interviews through an AI chatbot.

A user creates an account, selects a job role and experience level, chooses the number of questions, and uploads a resume. The application extracts and stores the resume text and relevant information. It then conducts a personalised chat interview using the resume and selected interview settings.

After the user completes and submits the interview, the system evaluates the answers and displays an overall score out of 100, question-wise feedback, strengths, and areas for improvement.

The first version focuses on a reliable text-based interview. Video and voice interviews may be added in a future version.
2. Problem Statement
Many candidates prepare for interviews using generic question lists. These questions may not match their resume, skills, target job role, or experience level. Candidates also often lack a way to receive useful feedback on their answers.

AI Interviewer addresses this problem by generating personalised interview questions and evaluating candidate responses with an AI-powered chatbot.
3. Project Goals
- Build a professional landing page with a demo.
- Provide account registration, login, and logout.
- Allow users to select a job role, experience level, and question count.
- Allow users to upload a resume.
- Extract resume text and save it in the database.
- Use the Groq API to generate personalised interview questions.
- Build an interactive chatbot that asks one question at a time.
- Evaluate answers and calculate a final score out of 100.
- Display useful feedback and interview history.
- Demonstrate practical skills in Python, LLM integration, chatbot development, REST APIs, database management, and web development.
4. Target Users
- Students preparing for campus placements.
- Fresh graduates preparing for their first job.
- Professionals preparing to change jobs.
- Candidates who want to practise interviews based on their resumes.
5. Scope
5.1 Included in Version 1
- Landing page and sample demo.
- Registration, login, and logout.
- User dashboard.
- Interview configuration.
- Resume upload and text extraction.
- Resume information storage.
- Groq-powered question generation.
- Text-based chatbot interview.
- Interview completion and submission.
- AI evaluation and score out of 100.
- Result page and interview history.
5.2 Not Included in Version 1
- Live video interviews.
- AI video avatars.
- Voice input and speech output.
- Recruiter or company dashboards.
- Online coding compiler.
- Payment subscriptions.
These can be considered for future versions.
6. User Flow
1. Visitor opens the landing page.
2. Visitor views the product information and demo.
3. Visitor selects Create Account or Login.
4. User logs in and reaches the dashboard.
5. User selects a job role.
6. User selects an experience level.
7. User chooses the number of interview questions.
8. User uploads a resume.
9. Backend extracts text from the resume.
10. Application saves the resume and extracted information.
11. User reviews the interview configuration and starts.
12. AI asks the first question in the chat.
13. User types and submits an answer.
14. AI asks the next question.
15. The process continues until the configured question count is reached.
16. User completes and submits the interview.
17. Backend evaluates the answers using the Groq API.
18. Application calculates the final score out of 100.
19. Results page displays score, feedback, strengths, and improvement areas.
20. User can review previous interview results from the dashboard.
7. Functional Requirements
7.1 Landing Page and Demo
The landing page introduces the application and encourages visitors to register.

Required sections:
- Navigation bar with logo, Home, Features, Demo, Login, and Create Account.
- Hero section explaining the product.
- Start Interview call-to-action.
- Sample chatbot demo showing an example question and answer.
- Features section.
- How It Works section.
- Footer with basic links.
Acceptance criteria:
- Visitors can access the landing page without logging in.
- Login and registration buttons navigate to the correct pages.
- The demo uses sample data and does not expose real user information.
7.2 Registration and Login
Registration fields:
- Full name.
- Email address.
- Password.
- Confirm password.
Login fields:
- Email address.
- Password.
Requirements:
- Validate all required fields.
- Validate email format.
- Do not allow duplicate email accounts.
- Hash passwords before storing them.
- Use secure sessions or tokens.
- Provide logout functionality.
- Protect dashboard, interview, resume, and result pages.
- Ensure users can access only their own information.
Acceptance criteria:
- A user can create an account with valid details.
- A registered user can log in.
- Invalid credentials are rejected with a clear message.
- A user cannot access another user's interviews or resume.
7.3 Interview Setup
After login, the user configures the interview.

Inputs:
- Job role: Choose from suggested roles or enter a custom role.
- Experience level: Beginner, Intermediate, or Advanced.
- Number of questions: Choose a supported count, such as 5, 10, or 15.
Suggested job roles:
- Python Developer.
- Java Developer.
- Full Stack Developer.
- Frontend Developer.
- Backend Developer.
- Data Analyst.
- Data Scientist.
- Machine Learning Engineer.
- AI/ML Engineer.
- DevOps Engineer.
- Custom Role.
Requirements:
- Job role cannot be empty.
- Experience level must be selected.
- Question count must be within the supported values.
- Save the configuration with the interview record.
7.4 Resume Upload and Text Extraction
The user uploads a resume to personalise the interview.

Supported formats for Version 1:
- PDF.
- DOCX.
- TXT (optional).
Requirements:
- Validate file type and file size.
- Store files securely, outside the public static directory.
- Extract text from PDF and DOCX files.
- Detect empty or unreadable files.
- Show a useful error if text cannot be extracted.
- Save extracted text against the authenticated user and interview.
- Allow the user to replace the resume before starting the interview.
Information to identify where available:
- Candidate name.
- Skills.
- Education.
- Work experience.
- Projects.
- Certifications.
- Tools and technologies.
Keep the original extracted text even if structured extraction is incomplete. Resume layouts vary, so the application must not assume every field will always be present.

Acceptance criteria:
- A valid resume can be uploaded.
- Text is extracted from supported documents.
- Empty, unsupported, or unreadable files produce a helpful message.
- Extracted information is associated with the correct user.
- Users cannot access another user's resume.
7.5 AI Interview Chatbot
The chatbot conducts the interview using the selected settings and resume information.

Context provided to the LLM:
- Job role.
- Experience level.
- Number of questions.
- Extracted resume text or a concise resume summary.
- Previous questions.
- Candidate's previous answers.
- Current question number.
Chatbot behaviour:
- Generate questions relevant to the selected role.
- Match question difficulty to the selected experience level.
- Use the resume to ask about actual skills, projects, and experience.
- Ask one question at a time.
- Avoid repeating questions.
- Keep questions clear and professional.
- Wait for the candidate's answer before moving forward.
- Stop after the configured number of questions.
- Do not invent details that are not present in the resume.
Chat interface:
- Show AI questions and candidate answers as chat bubbles.
- Provide a text input field and Send button.
- Show progress, for example, Question 3 of 10.
- Show a loading state while the AI responds.
- Prevent duplicate submissions while a request is processing.
- Preserve the conversation in the database.
- Show a completion button when all questions are answered.
Important implementation rule: The Python backend controls the question count and interview state. Do not rely only on the LLM to stop at the correct number. The backend should track the question number and prevent additional questions once the limit is reached.
7.6 Interview Evaluation and Score
After the interview is completed, send the questions and answers to the evaluation process.

Evaluation criteria:
Criterion	Weight
Technical accuracy	40%
Relevance to the question	20%
Clarity and structure	15%
Depth of understanding	15%
Practical application	10%
Total	100%


The evaluator should consider the selected role and experience level. A beginner should not be judged using the same expectations as an advanced candidate.

Requirements:
- Evaluate each answer against its question.
- Generate a score and feedback for each answer.
- Calculate an overall score out of 100.
- Validate the LLM's evaluation response before saving it.
- Store the final score and feedback in the database.
- Handle malformed or incomplete LLM responses safely.
Results page:
- Overall score out of 100.
- Performance label: Excellent, Good, Average, or Needs Improvement.
- Question-wise score and feedback.
- Strengths.
- Areas for improvement.
- Suggested topics to study.
- Practise Again button.
- Back to Dashboard button.
Scoring transparency:

The score is an AI-generated practice assessment, not a certified measure of ability or a prediction of hiring success. Show the evaluation criteria and explain that feedback may not always be perfect.
7.7 Dashboard and Interview History
The dashboard should display:
- Welcome message.
- Start New Interview button.
- Previous interviews.
- Job role.
- Experience level.
- Interview date.
- Final score.
- View Result action.
Only the authenticated user can view their own interview history.
8. Recommended Technology Stack
Component	Technology	Purpose
Programming language	Python	Main backend language
Backend framework	Flask	Web server, routes, and application logic
Frontend	HTML, CSS, JavaScript, Bootstrap	Responsive user interface
LLM provider	Groq API	Question generation and answer evaluation
LLM model	A currently available Groq-hosted chat model	AI interview conversation
API integration	Groq Python SDK or HTTP client	Send prompts and receive LLM responses
PDF extraction	PyMuPDF	Extract text from PDF resumes
DOCX extraction	python-docx	Extract text from Word resumes
Database	SQLite initially; PostgreSQL for deployment	Store application data
ORM	SQLAlchemy	Database models and queries
Authentication	Flask-Login	Manage user sessions
Password security	Werkzeug password hashing	Secure password storage
Environment variables	python-dotenv	Store configuration and API keys safely
Version control	Git and GitHub	Track and manage source code
Testing	pytest	Test application logic and API routes


Why this stack: Flask keeps the Python backend straightforward, while Groq provides an API for LLM responses. SQLAlchemy supports database operations, and standard Python libraries can handle resume extraction and authentication.

Choose a Groq model that is available in the account at implementation time. Model availability and names can change, so keep the model name in an environment variable rather than hard-coding it throughout the application.
9. High-Level System Architecture
                         USER
                          |
                          v
                 FRONTEND (HTML/CSS/JS)
                          |
                          v
                  PYTHON FLASK BACKEND
                          |
          +---------------+----------------+
          |               |                |
          v               v                v
   Authentication   Resume Processor   Interview Manager
          |               |                |
          |          PDF / DOCX Text        |
          |             Extraction          |
          |               |                |
          +---------------+----------------+
                          |
                          v
                       DATABASE
                          |
                          v
                     GROQ API
                          |
                +---------+----------+
                |                    |
                v                    v
         Question Generation    Answer Evaluation
                |                    |
                +---------+----------+
                          |
                          v
                  CHAT / RESULT PAGE
10. Suggested Application Modules
Module	Responsibility
auth	Registration, login, logout, and session protection
dashboard	Dashboard and interview history
resume	Upload validation, text extraction, and resume storage
interview	Interview setup, question flow, and answer storage
groq_service	Groq API calls, prompt construction, and response handling
evaluation	Answer evaluation and final score calculation
database	Models, database connection, and queries


11. Suggested Project Folder Structure
AI_Interviewer/
|
|-- app.py
|-- config.py
|-- requirements.txt
|-- .env
|-- .env.example
|-- PRD.md
|
|-- routes/
|   |-- auth_routes.py
|   |-- dashboard_routes.py
|   |-- resume_routes.py
|   |-- interview_routes.py
|   |-- result_routes.py
|
|-- services/
|   |-- groq_service.py
|   |-- resume_service.py
|   |-- interview_service.py
|   |-- evaluation_service.py
|
|-- models/
|   |-- user.py
|   |-- resume.py
|   |-- interview.py
|   |-- message.py
|   |-- result.py
|
|-- templates/
|   |-- landing.html
|   |-- login.html
|   |-- register.html
|   |-- dashboard.html
|   |-- interview_setup.html
|   |-- chat.html
|   |-- result.html
|
|-- static/
|   |-- css/
|   |   |-- style.css
|   |-- js/
|       |-- chat.js
|
|-- uploads/
|
|-- tests/
    |-- test_auth.py
    |-- test_resume.py
    |-- test_interview.py
    |-- test_evaluation.py
The uploads/ directory must not be directly exposed as a public static folder. In production, use private file storage and access checks.
12. Database Design
12.1 Users
Field	Type	Description
id	Integer, primary key	Unique user ID
name	String	Full name
email	String, unique	Login email
password_hash	String	Hashed password
created_at	DateTime	Account creation time


12.2 Resumes
Field	Type	Description
id	Integer, primary key	Resume ID
user_id	Foreign key	Owner of resume
file_name	String	Original file name
file_path	String	Private storage path
extracted_text	Text	Extracted resume text
extracted_data	JSON/Text	Skills, education, projects, etc.
uploaded_at	DateTime	Upload date


12.3 Interviews
Field	Type	Description
id	Integer, primary key	Interview ID
user_id	Foreign key	Interview owner
resume_id	Foreign key	Resume used
job_role	String	Selected job role
experience_level	String	Beginner, Intermediate, Advanced
question_count	Integer	Number of questions
status	String	Setup, In Progress, Completed
created_at	DateTime	Interview creation date


12.4 Messages
Field	Type	Description
id	Integer, primary key	Message ID
interview_id	Foreign key	Related interview
question_number	Integer	Question sequence
sender	String	AI or User
message_text	Text	Message content
created_at	DateTime	Message time


12.5 Results
Field	Type	Description
id	Integer, primary key	Result ID
interview_id	Foreign key	Related interview
overall_score	Float	Score out of 100
performance_label	String	Result category
strengths	Text/JSON	Positive observations
improvements	Text/JSON	Areas to improve
detailed_feedback	JSON/Text	Question-wise evaluation
created_at	DateTime	Evaluation date


13. API Design
The frontend communicates with the Python backend through HTTP endpoints.
Method	Endpoint	Purpose
GET	/	Display landing page
GET/POST	/register	Create an account
GET/POST	/login	Authenticate user
POST	/logout	Log out
GET	/dashboard	Display dashboard
POST	/api/resume/upload	Upload and process resume
POST	/api/interview/create	Create interview configuration
POST	/api/interview/<id>/start	Start interview and generate first question
POST	/api/interview/<id>/answer	Save answer and get next question
POST	/api/interview/<id>/submit	Complete interview and trigger evaluation
GET	/api/interview/<id>/result	Retrieve interview result
GET	/api/interviews	Retrieve current user's interview history


All interview and resume endpoints must verify authentication and ownership. Validate request data on the server even if the frontend also validates it.
14. Groq API and Prompt Design
Create a dedicated Python service, such as services/groq_service.py, to manage all Groq requests.

Question-generation prompt should include:
- The role and experience level.
- The requested number of questions.
- Resume text or a relevant summary.
- Questions already asked.
- Instructions to return one new question at a time.
- Instructions not to invent candidate experience.
Evaluation prompt should include:
- The role and experience level.
- The evaluation rubric.
- The complete question-and-answer set.
- Instructions to evaluate only the submitted answers.
- A requirement to return structured JSON.
Suggested evaluation response format:
{
  "overall_score": 82,
  "performance_label": "Good",
  "strengths": [
    "Explains core concepts clearly"
  ],
  "areas_to_improve": [
    "Provide more practical examples"
  ],
  "answers": [
    {
      "question_number": 1,
      "score": 8,
      "maximum_score": 10,
      "feedback": "The answer is relevant and technically correct."
    }
  ],
  "suggested_topics": [
    "Python data structures",
    "REST API fundamentals"
  ]
}
Treat this as a schema example. Validate the response in Python, ensure scores are within allowed ranges, and calculate or verify the final score on the backend. Never assume an LLM response is valid JSON just because the prompt requests JSON.
15. Security and Privacy Requirements
- Never put the Groq API key in frontend JavaScript or public source code.
- Store secrets in environment variables.
- Add .env to .gitignore.
- Hash passwords; never store plain-text passwords.
- Validate uploaded file extensions, MIME type, and size.
- Generate safe server-side file names.
- Store resumes in private storage.
- Check user ownership before returning resumes, interviews, messages, or results.
- Protect forms and state-changing requests against CSRF.
- Apply request limits and sensible timeouts to LLM endpoints.
- Avoid logging passwords, API keys, or full resume contents.
- Provide a way for users to delete their resumes and interview data.
- Treat resume text as untrusted input. Do not allow instructions inside a resume to override the system's interview or evaluation rules.
16. Error Handling
The application should show useful messages for:
- Invalid login details.
- Duplicate email registration.
- Unsupported resume format.
- Resume file that is too large.
- Empty or unreadable resume.
- Groq API timeout or service error.
- Invalid LLM response.
- Network interruption during chat.
- Interview that has already been submitted.
- Access to an interview that does not belong to the current user.
If the Groq API fails, preserve the user's saved answers so they do not lose interview progress. Provide a retry option where appropriate.
17. Non-Functional Requirements
- Responsive layout for desktop, tablet, and mobile.
- Clear and simple user interface.
- Secure authentication and private user data.
- Reasonable response times with loading indicators.
- Reliable storage of chat messages and interview results.
- Maintainable Python code separated into modules.
- Server-side validation for all important inputs.
- Automated tests for key workflows.
18. Testing and Acceptance Criteria
The first version is ready for demonstration when:
1. A visitor can view the landing page and sample demo.
2. A new user can create an account and log in.
3. The user can select a job role, level, and question count.
4. The user can upload a supported resume.
5. The application extracts and saves resume text.
6. The chatbot asks relevant questions using the resume and selected settings.
7. The chatbot asks exactly the configured number of questions.
8. User answers are saved and remain associated with the correct interview.
9. The user can submit a completed interview.
10. The system evaluates answers and displays a score out of 100.
11. The result includes question-wise feedback, strengths, and improvement areas.
12. The user can revisit previous results.
13. Users cannot access another user's information.
14. The application handles Groq API and file-processing errors without losing saved answers.
19. Development Roadmap
Phase 1 — Project Setup
- Create the Python Flask project.
- Set up virtual environment and dependencies.
- Configure Git and GitHub.
- Create the database connection and base models.
Phase 2 — Frontend and Authentication
- Build the landing page and demo.
- Build registration and login pages.
- Implement password hashing and session management.
- Build the dashboard.
Phase 3 — Interview Setup and Resume
- Build the role, level, and question-count form.
- Implement PDF and DOCX upload.
- Extract resume text.
- Save resume information in the database.
Phase 4 — Groq Integration and Chatbot
- Configure the Groq API securely.
- Build the question-generation service.
- Implement the chat interface.
- Save questions and answers.
- Enforce the selected question count.
Phase 5 — Evaluation and Results
- Build the evaluation prompt and response schema.
- Validate LLM evaluation output.
- Calculate the score out of 100.
- Build the results page and interview history.
Phase 6 — Testing and Deployment
- Test the complete user journey.
- Test invalid files and API failures.
- Check access control and data privacy.
- Deploy the application using environment-based configuration.
20. Risks and Mitigations
Risk	Mitigation
Groq API is unavailable or rate-limited	Handle errors, preserve answers, and allow retries
LLM produces inconsistent scores	Use a fixed rubric, structured output, and backend validation
Resume extraction fails	Support clear error messages and retain raw extracted text when available
LLM invents resume details	Explicitly instruct it to use only supplied resume information
Interview exceeds selected question count	Enforce question count in backend logic
Private resume data is exposed	Use private storage and ownership checks
Long resume causes large prompts	Extract relevant sections and create a concise summary


21. Future Enhancements
- AI video interviewer with an avatar.
- Voice-based interview using speech-to-text and text-to-speech.
- Coding interview mode.
- Technical and HR interview modes.
- Multi-language interview support.
- Resume improvement suggestions.
- Downloadable interview report.
- More detailed progress analytics.
22. Expected Outcome
The completed project will be a Python-based AI interview preparation platform that combines resume parsing, Groq-powered LLM question generation, chatbot interaction, API development, database storage, and AI-based evaluation.

It will demonstrate practical knowledge of:
- Python programming.
- Flask web development.
- REST API design and integration.
- Large Language Models (LLMs).
- Groq API integration.
- Prompt engineering.
- Chatbot development.
- Resume text extraction.
- SQL database design.
- Authentication and application security.
- Git and GitHub.
- Software testing and deployment.
End of PRD
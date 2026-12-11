import html
import os

import streamlit as st
from dotenv import load_dotenv

import ai_helpers
import avatar
import utils


load_dotenv()

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="expanded",
)

utils.init_db()


def css() -> None:
    st.markdown(
        """
        <style>
        :header {visibility: hidden;}
        .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px;}
        [data-testid="stSidebar"] {background: #111827;}
        .hero {
            border: 1px solid rgba(148,163,184,.18); border-radius: 24px;
            padding: 3.2rem 3rem; background: radial-gradient(circle at 85% 20%, rgba(108,99,255,.28), transparent 34%), #0f172a;
            margin-bottom: 1.5rem;
        }
        .hero h1 {font-size: 3.2rem; line-height: 1.05; margin: 0 0 1rem 0;}
        .hero p {color: #cbd5e1; font-size: 1.12rem; max-width: 680px;}
        .card {border: 1px solid rgba(148,163,184,.18); border-radius: 18px; padding: 1.25rem; background: #111827; height: 100%;}
        .card h3 {margin-top: 0;}
        .metric-box {border: 1px solid rgba(148,163,184,.18); border-radius: 16px; padding: 1.2rem; background: #111827;}
        .score {font-size: 4.2rem; font-weight: 800; color: #8B85FF; line-height: 1;}
        .small-muted {color: #94A3B8;}
        .demo-bubble {border-radius: 16px; padding: 1rem; margin: .6rem 0;}
        .demo-ai {background: #1E293B; border-left: 4px solid #6C63FF;}
        .demo-user {background: #312E81; border-left: 4px solid #38BDF8;}
        [data-testid="stChatMessage"] p {
            font-size: 1.16rem;
            line-height: 1.55;
        }
        [data-testid="stChatMessage"] {
            font-size: 1.16rem;
        }
        div[data-testid="stForm"] {border: 1px solid rgba(148,163,184,.18); border-radius: 16px; padding: 1.2rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session() -> None:
    defaults = {
        "page": "landing",
        "user": None,
        "current_interview_id": None,
        "demo_step": 0,
        "demo_answers": [],
        "demo_result": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


css()
init_session()


def navigate(page: str) -> None:
    st.session_state.page = page
    st.rerun()


def require_login() -> dict | None:
    if not st.session_state.user:
        navigate("login")
        return None
    return st.session_state.user


def landing_page() -> None:
    col1, col2 = st.columns([1.1, 1], gap="large")
    with col1:
        st.markdown(
            """
            <div class="hero">
              <h1>Practice interviews that feel personal.</h1>
              <p>Upload your resume, choose a target role, and get resume-aware questions,
              instant answer feedback, and an actionable performance report.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Start Interview", type="primary", use_container_width=True):
                navigate("register" if not st.session_state.user else "dashboard")
        with b2:
            if st.button("View Demo", use_container_width=True):
                navigate("demo")
    with col2:
        st.markdown(
            """
            <div class="card">
              <h3>Live interview preview</h3>
              <div class="demo-bubble demo-ai"><b>AI Interviewer</b><br>Tell me about a Python project in your resume.</div>
              <div class="demo-bubble demo-user"><b>You</b><br>I built a Streamlit dashboard that extracts and visualizes sales data.</div>
              <div class="demo-bubble demo-ai"><b>AI Interviewer</b><br>What challenge did you encounter, and how did you solve it?</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Everything you need to prepare")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="card"><h3>Resume-aware questions</h3><p>Every question is grounded in your skills, projects, and experience.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><h3>Role-specific practice</h3><p>Choose a job role and difficulty matched to your experience level.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="card"><h3>Actionable evaluation</h3><p>Receive an overall score, strengths, weaknesses, and study topics.</p></div>', unsafe_allow_html=True)

    st.markdown("### How it works")
    h1, h2, h3, h4 = st.columns(4)
    for column, title, text in [
        (h1, "1. Create account", "Register securely with a hashed password."),
        (h2, "2. Configure", "Select role, level, question count, and resume."),
        (h3, "3. Interview", "Answer one personalized question at a time."),
        (h4, "4. Improve", "Review the score and question-wise feedback."),
    ]:
        with column:
            st.markdown(f'<div class="card"><h3>{html.escape(title)}</h3><p>{html.escape(text)}</p></div>', unsafe_allow_html=True)

    st.markdown("<br><hr><span class='small-muted'>AI Interviewer - Practice platform. Scores are AI-generated assessments, not hiring predictions.</span>", unsafe_allow_html=True)


def demo_page() -> None:
    st.markdown("## Interactive Demo")
    st.caption("Try the interview flow with sample candidate answers. No account is needed.")

    questions = [
        "Please introduce yourself: summarize your education, recent experience, and why you want to work as a Python Developer.",
        "Your sample resume mentions building a Streamlit sales dashboard. What was the business problem, and how did Python help solve it?",
        "How would you approach debugging an unexpected issue in a Streamlit application?",
    ]
    step = st.session_state.demo_step
    answers = st.session_state.demo_answers

    for index, question in enumerate(questions[: step + 1]):
        with st.chat_message("HR Interviewer"):
            st.markdown("**HR Interviewer**")
            st.write(question)
        if index < len(answers):
            with st.chat_message("You"):
                st.markdown("**You**")
                st.write(answers[index])

    if step < len(questions):
        with st.form("demo_answer_form", clear_on_submit=True):
            answer = st.text_area(
                f"Your answer (Demo question {step + 1} of {len(questions)})",
                height=150,
            )
            submitted = st.form_submit_button("Submit Demo Answer", type="primary")
        if submitted:
            if len(answer.strip()) < 3:
                st.error("Please enter an answer.")
            else:
                answers.append(answer.strip())
                st.session_state.demo_answers = answers
                st.session_state.demo_step = step + 1
                st.rerun()
    else:
        if st.session_state.demo_result is None:
            sample_pairs = [
                {"question_number": index + 1, "question": question, "answer": answer}
                for index, (question, answer) in enumerate(zip(questions, answers))
            ]
            st.session_state.demo_result = ai_helpers.evaluate_answers(
                "Python Developer",
                "Beginner",
                sample_pairs,
            )
        result = st.session_state.demo_result
        st.markdown("### Interview performance")
        score_col, label_col = st.columns(2)
        with score_col:
            st.metric("Overall score", f"{result['overall_score']}/100")
        with label_col:
            st.metric("Performance", result["performance_label"])

        strengths_col, improve_col = st.columns(2)
        with strengths_col:
            st.markdown("#### Strengths")
            for item in result["strengths"]:
                st.write(f"- {item}")
        with improve_col:
            st.markdown("#### Areas to improve")
            for item in result["areas_to_improve"]:
                st.write(f"- {item}")

        st.markdown("#### Answer feedback")
        for question, answer, feedback in zip(questions, answers, result["answers"]):
            with st.expander(f"Question {feedback['question_number']} - {feedback['score']}/{feedback['maximum_score']}"):
                st.markdown(f"**Interviewer:** {question}")
                st.markdown(f"**Candidate:** {answer}")
                st.write(feedback["feedback"])
        st.caption("This score is an AI-generated practice assessment, not a prediction of hiring success.")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Practise Again", type="primary", use_container_width=True):
                st.session_state.demo_step = 0
                st.session_state.demo_answers = []
                st.session_state.demo_result = None
                st.rerun()
        with c2:
            if st.button("Create Account", use_container_width=True):
                navigate("register")

    if st.button("Back to Home"):
        navigate("landing")


def auth_page(mode: str) -> None:
    if st.session_state.user:
        navigate("dashboard")
        return
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("## Create your interview workspace" if mode == "register" else "## Welcome back")
        st.caption("Practice confidently with private, resume-aware interviews.")
    with right:
        if mode == "register":
            with st.form("register_form", clear_on_submit=False):
                name = st.text_input("Full name")
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create Account", type="primary", use_container_width=True)
            if submitted:
                if not name.strip():
                    st.error("Full name is required.")
                elif not utils.validate_email(email):
                    st.error("Enter a valid email address.")
                elif len(password) < 8:
                    st.error("Password must be at least 8 characters.")
                elif password != confirm:
                    st.error("Passwords do not match.")
                else:
                    result = utils.create_user(name, email, password)
                    if not result["ok"]:
                        st.error(result["error"])
                    else:
                        st.session_state.user = result["user"]
                        st.success("Account created successfully.")
                        navigate("dashboard")
            if st.button("Already have an account? Login"):
                navigate("login")
        else:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
            if submitted:
                user = utils.authenticate_user(email, password)
                if user:
                    st.session_state.user = user
                    navigate("dashboard")
                else:
                    st.error("Invalid email or password.")
            if st.button("Need an account? Create one"):
                navigate("register")


def dashboard_page() -> None:
    user = require_login()
    if not user:
        return
    st.markdown(f"## Welcome, {html.escape(user['name'])}")
    st.caption("Prepare for your next interview.")
    b1, b2 = st.columns(2)
    with b1:
        if st.button("Start New Interview", type="primary", use_container_width=True):
            navigate("setup")
    with b2:
        if st.button("Try Demo", use_container_width=True):
            st.session_state.demo_step = 0
            st.session_state.demo_answers = []
            navigate("demo")

    interviews = utils.get_user_interviews(user["id"])
    st.markdown("### Previous interviews")
    if not interviews:
        st.info("No interviews yet. Create your first interview when you are ready.")
        return
    for interview in interviews:
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([2.2, 1.4, 1.2, 1.2, 1.4])
            c1.markdown(f"**{html.escape(interview['job_role'])}**")
            c2.write(interview["experience_level"])
            c3.write(str(interview["created_at"])[:10])
            c4.write(f"{interview['overall_score']:.0f}/100" if interview["overall_score"] is not None else interview["status"])
            if c5.button("View / Continue", key=f"open_{interview['id']}"):
                st.session_state.current_interview_id = interview["id"]
                navigate("result" if interview["status"] == "Completed" else "interview")
            if interview["status"] != "Setup":
                with st.expander("Manage"):
                    if st.button("Delete interview and resume", key=f"delete_{interview['id']}"):
                        utils.delete_interview(interview["id"], user["id"])
                        st.success("Interview deleted.")
                        st.rerun()


def setup_page() -> None:
    user = require_login()
    if not user:
        return
    st.markdown("## Configure your interview")
    st.caption("Upload a resume and personalize the questions.")

    roles = [
        "Python Developer", "Java Developer", "Full Stack Developer",
        "Frontend Developer", "Backend Developer", "Data Analyst",
        "Data Scientist", "Machine Learning Engineer", "AI/ML Engineer",
        "DevOps Engineer", "Custom Role",
    ]
    role_choice = st.selectbox("Job role", roles)
    custom_role = st.text_input("Custom job role", placeholder="e.g. Cloud Solutions Architect") if role_choice == "Custom Role" else ""
    experience = st.radio("Experience level", ["Beginner", "Intermediate", "Advanced"], horizontal=True)
    question_count = st.select_slider("Number of questions", options=[5, 10, 15], value=5)
    st.caption("Question mix: approximately 45% resume-based, 10% introduction, and 45% role-specific.")
    resume = st.file_uploader("Upload resume", type=["pdf", "docx", "txt"], help="PDF, DOCX, or TXT. Maximum 5 MB.")

    if st.button("Back to Dashboard"):
        navigate("dashboard")

    if st.button("Start Interview", type="primary", use_container_width=True):
        job_role = custom_role.strip() if role_choice == "Custom Role" else role_choice
        if not job_role:
            st.error("Job role cannot be empty.")
        elif resume is None:
            st.error("Please upload a resume.")
        else:
            file_bytes = resume.getvalue()
            error = utils.validate_resume_file(resume.name, resume.type or "", len(file_bytes))
            if error:
                st.error(error)
            else:
                try:
                    extracted_text = utils.extract_resume_text(resume.name, file_bytes)
                except Exception as exc:
                    st.error(f"Resume could not be processed: {exc}")
                    return
                if not extracted_text:
                    st.error("No readable text was found in this resume.")
                    return
                resume_id = utils.save_resume(user["id"], resume.name, file_bytes, extracted_text)
                interview_id = utils.create_interview(
                    user["id"], resume_id, job_role, experience, question_count
                )
                if interview_id:
                    st.session_state.current_interview_id = interview_id
                    navigate("interview")


def interview_page() -> None:
    user = require_login()
    if not user:
        return
    interview_id = st.session_state.current_interview_id
    interview = utils.get_interview(interview_id, user["id"]) if interview_id else None
    if not interview:
        st.error("Interview not found or you do not have access.")
        if st.button("Back to Dashboard"):
            navigate("dashboard")
        return

    st.markdown(f"## {html.escape(interview['job_role'])} Interview")
    limit = int(interview["question_count"])
    question_categories = ai_helpers.question_categories(limit)
    qa_count = utils.get_answer_count(interview_id, limit)
    progress = min(1.0, qa_count / limit)
    st.progress(progress, text=f"Question {min(qa_count + 1, limit)} of {limit}")

    messages = utils.get_messages(interview_id)
    if interview["status"] == "Setup" and not any(message["sender"].lower() == "ai" for message in messages):
        try:
            first_question = ai_helpers.generate_question(
                interview["job_role"],
                interview["experience_level"],
                interview["extracted_text"],
                [],
                1,
                question_categories[0],
            )
            utils.add_message(interview_id, 1, "AI", first_question)
            utils.update_interview_status(interview_id, "In Progress")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not start the interview: {exc}")

    if interview["status"] == "Completed":
        navigate("result")
        return

    for message in utils.get_messages(interview_id):
        is_ai = message["sender"].lower() == "ai"
        speaker = "HR Interviewer" if is_ai else "You"
        with st.chat_message(speaker):
            st.markdown(f"**{speaker}**")
            st.write(message["message_text"])

    if qa_count >= limit:
        st.success("All questions have been answered.")
        if st.button("Evaluate Interview", type="primary", use_container_width=True):
            complete_pairs = utils.get_qa_pairs(interview_id)
            try:
                result = ai_helpers.evaluate_answers(
                    interview["job_role"],
                    interview["experience_level"],
                    complete_pairs,
                )
                utils.save_result(interview_id, result)
                utils.update_interview_status(interview_id, "Completed")
                navigate("result")
            except Exception as exc:
                st.error(f"The interview could not be evaluated: {exc}")
    else:
        current_number = qa_count + 1
        with st.form(f"answer_form_{interview_id}_{current_number}", clear_on_submit=True):
            answer = st.text_area(
                f"Your answer (Question {current_number} of {limit})",
                placeholder="Explain your thinking clearly and include examples when possible.",
                height=150,
            )
            submitted = st.form_submit_button("Submit Answer", type="primary", use_container_width=True)
        if submitted:
            answer = answer.strip()
            if len(answer) < 3:
                st.error("Please provide a more complete answer.")
            elif utils.has_answer(interview_id, current_number):
                st.warning("This answer is already saved.")
                st.rerun()
            else:
                utils.add_message(interview_id, current_number, "User", answer)
                if current_number < limit:
                    previous = [
                        message["message_text"]
                        for message in utils.get_messages(interview_id)
                        if message["sender"].lower() == "ai"
                    ]
                    try:
                        question = ai_helpers.generate_question(
                            interview["job_role"],
                            interview["experience_level"],
                            interview["extracted_text"],
                            previous,
                            current_number + 1,
                            question_categories[current_number],
                        )
                        utils.add_message(interview_id, current_number + 1, "AI", question)
                    except Exception as exc:
                        st.error(f"Could not generate the next question: {exc}")
                        # The answer remains saved; user can retry by reloading or submitting again.
                        return
                st.rerun()

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Back to Dashboard"):
            navigate("dashboard")
    with c2:
        available, message = avatar.get_avatar_status()
        if available:
            url = avatar.get_managed_agent_url()
            if url:
                st.link_button("Open Video Interview", url)
        else:
            st.caption(message)


def result_page() -> None:
    user = require_login()
    if not user:
        return
    interview_id = st.session_state.current_interview_id
    result = utils.get_result(interview_id, user["id"]) if interview_id else None
    if not result:
        st.error("Result not found or you do not have access.")
        if st.button("Back to Dashboard"):
            navigate("dashboard")
        return

    interview = result["interview"]
    st.markdown("## Interview Result")
    m1, m2, m3 = st.columns([1, 1, 2])
    with m1:
        st.markdown('<div class="metric-box"><div class="small-muted">Overall score</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="score">{result["overall_score"]:.0f}</div><b>out of 100</b></div>', unsafe_allow_html=True)
    with m2:
        st.markdown('<div class="metric-box"><div class="small-muted">Performance</div>', unsafe_allow_html=True)
        st.markdown(f"<h2>{html.escape(result['performance_label'])}</h2></div>", unsafe_allow_html=True)
    with m3:
        st.markdown('<div class="metric-box"><div class="small-muted">Interview</div>', unsafe_allow_html=True)
        st.markdown(f"<h3>{html.escape(interview['job_role'])}</h3><p>{html.escape(interview['experience_level'])} level</p></div>", unsafe_allow_html=True)

    st.info("This is an AI-generated practice assessment, not a certified measure of ability or a prediction of hiring success. Feedback may not always be perfect.")

    s1, s2 = st.columns(2)
    with s1:
        st.markdown("### Strengths")
        if result["strengths"]:
            for item in result["strengths"]:
                st.write(f"- {item}")
        else:
            st.write("- No strengths were identified.")
    with s2:
        st.markdown("### Areas to improve")
        if result["areas_to_improve"]:
            for item in result["areas_to_improve"]:
                st.write(f"- {item}")
        else:
            st.write("- No improvement areas were identified.")

    st.markdown("### Suggested topics")
    if result["suggested_topics"]:
        st.write(", ".join(result["suggested_topics"]))

    st.markdown("### Question-wise feedback")
    for answer in result["answers"]:
        with st.expander(f"Question {answer['question_number']} - {answer['score']}/{answer['maximum_score']}"):
            st.write(answer["feedback"])

    with st.expander("Evaluation criteria"):
        st.markdown(
            """
            - Technical accuracy: 40%
            - Relevance to the question: 20%
            - Clarity and structure: 15%
            - Depth of understanding: 15%
            - Practical application: 10%
            """
        )

    b1, b2 = st.columns(2)
    with b1:
        if st.button("Practise Again", type="primary", use_container_width=True):
            navigate("setup")
    with b2:
        if st.button("Back to Dashboard", use_container_width=True):
            navigate("dashboard")


def sidebar() -> None:
    with st.sidebar:
        st.markdown("## AI Interviewer")
        if st.session_state.user:
            st.caption(st.session_state.user["email"])
            if st.button("Dashboard", use_container_width=True):
                navigate("dashboard")
            if st.button("New Interview", use_container_width=True):
                navigate("setup")
            if st.button("Try Demo", use_container_width=True):
                st.session_state.demo_step = 0
                st.session_state.demo_answers = []
                navigate("demo")
            if st.button("Logout", use_container_width=True):
                st.session_state.user = None
                st.session_state.current_interview_id = None
                navigate("landing")
        else:
            if st.button("Home", use_container_width=True):
                navigate("landing")
            if st.button("Try Demo", use_container_width=True):
                st.session_state.demo_step = 0
                st.session_state.demo_answers = []
                navigate("demo")
            if st.button("Login", use_container_width=True):
                navigate("login")
            if st.button("Create Account", use_container_width=True):
                navigate("register")


sidebar()

page = st.session_state.page
if page == "landing":
    landing_page()
elif page == "demo":
    demo_page()
elif page == "register":
    auth_page("register")
elif page == "login":
    auth_page("login")
elif page == "dashboard":
    dashboard_page()
elif page == "setup":
    setup_page()
elif page == "interview":
    interview_page()
elif page == "result":
    result_page()
else:
    landing_page()

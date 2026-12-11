import pandas as pd
import plotly.express as px
import streamlit as st

from analytics import (
    experience_chart,
    parse_skills,
    review_status_chart,
    skill_gap_chart,
)
from database import (
    REVIEW_STATUSES,
    create_tables,
    delete_candidate,
    get_all_candidates,
    save_candidate,
    update_status,
)
from interview import generate_interview_questions
from job_templates import (
    DATA_ANALYST_SKILLS,
    PREFERRED_SKILLS,
    generate_job_description,
)
from resume_parser import extract_resume_text
from workflow import app as screening_workflow


EXPERIENCE_OPTIONS = [
    "Entry Level (0-2 years)",
    "Mid Level (3-5 years)",
    "Senior Level (more than 5 years)",
]


def show_home():
    st.header("Recruitment Overview")
    candidates = get_all_candidates()
    under_review = sum(
        candidate["status"] == "In Progress" for candidate in candidates
    )
    completed = sum(
        candidate["status"] in {"Shortlisted", "Not Selected"}
        for candidate in candidates
    )
    pending = sum(
        candidate["status"] == "Pending Review" for candidate in candidates
    )
    total_column, pending_column, review_column, completed_column = st.columns(4)
    total_column.metric("Total Candidates", len(candidates))
    pending_column.metric("Pending Review", pending)
    review_column.metric("Under Review", under_review)
    completed_column.metric("Completed Reviews", completed)

    if not candidates:
        st.info("No candidates have been screened yet.")
        return

    data = pd.DataFrame(candidates).rename(columns={
        "candidate_name": "Candidate",
        "job_role": "Job Role",
        "experience_level": "Experience",
        "matched_skills": "Matched Skills",
        "missing_skills": "Missing Skills",
        "recommendation": "Recommendation",
        "status": "Status",
        "created_at": "Created",
    })
    left, right = st.columns(2)
    with left:
        st.plotly_chart(experience_chart(data), width="stretch")
    with right:
        st.plotly_chart(review_status_chart(data), width="stretch")

    matched = []
    missing = []
    for candidate in candidates:
        matched.extend(parse_skills(candidate["matched_skills"]))
        missing.extend(parse_skills(candidate["missing_skills"]))
    st.plotly_chart(
        skill_gap_chart(", ".join(matched), ", ".join(missing)),
        width="stretch",
    )
    st.caption(
        "Skill counts reflect evidence reported in resumes, not actual ability "
        "or hiring suitability."
    )
    st.subheader("Recent Candidate Reviews")
    st.dataframe(
        data.head(3)[
            ["Candidate", "Job Role", "Experience", "Status", "Created"]
        ],
        width="stretch",
        hide_index=True,
    )


def show_job_requirements():
    st.header("Data Analyst job requirements")
    experience = st.selectbox(
        "Experience level",
        EXPERIENCE_OPTIONS,
        key="requirements_experience",
    )
    st.subheader("Required skills")
    st.write(", ".join(DATA_ANALYST_SKILLS))
    st.subheader("Preferred skills")
    st.write(", ".join(PREFERRED_SKILLS))
    st.subheader("Generated job description")
    st.text(generate_job_description(experience))


def show_resume_screening():
    st.header("Resume screening")
    candidate_name = st.text_input("Candidate name", key="candidate_name")
    experience = st.selectbox(
        "Target role experience level",
        EXPERIENCE_OPTIONS,
        key="screening_experience",
    )
    job_description = generate_job_description(experience)
    with st.expander("Review job description"):
        st.text(job_description)

    resume_file = st.file_uploader(
        "Upload a resume PDF",
        type=["pdf"],
        key="resume_pdf",
    )

    if st.button("Screen candidate", type="primary"):
        if not candidate_name.strip():
            st.error("Enter the candidate name.")
        elif resume_file is None:
            st.error("Upload a resume PDF.")
        else:
            with st.spinner("Extracting resume and running AI screening..."):
                resume_text = extract_resume_text(resume_file)
                if not resume_text:
                    st.error("No readable text was found in the uploaded PDF.")
                else:
                    result = screening_workflow.invoke({
                        "candidate_name": candidate_name.strip(),
                        "resume": resume_text,
                        "job_description": job_description,
                    })
                    status = "Pending Review"
                    candidate_id = save_candidate(
                        candidate_name=candidate_name.strip(),
                        job_role="Data Analyst",
                        experience_level=result["experience_level"],
                        matched_skills=result["matched_skills"],
                        missing_skills=result["missing_skills"],
                        recommendation=result["recommendation"],
                        status=status,
                    )
                    st.session_state["screening_result"] = {
                        "candidate_id": candidate_id,
                        "candidate_name": candidate_name.strip(),
                        "result": result,
                        "status": status,
                    }

    screening = st.session_state.get("screening_result")
    if screening:
        result = screening["result"]
        st.success("Screening saved. A recruiter must review the assessment.")
        st.subheader(f"Results for {screening['candidate_name']}")
        left, right = st.columns(2)
        with left:
            st.metric("Experience", result["experience_level"])
            st.metric("Skill match", result["skill_match"])
            st.metric("Demonstrated skills", len(parse_skills(result["matched_skills"])))
        with right:
            st.metric(
                "Not demonstrated",
                len(parse_skills(result["missing_skills"])),
            )
            st.write("**Assessment rationale**")
            st.write(result["assessment_reason"])

        st.plotly_chart(
            skill_gap_chart(
                result["matched_skills"],
                result["missing_skills"],
            ),
            width="stretch",
        )
        st.caption(
            "These counts describe reported resume evidence, not actual "
            "ability or hiring suitability."
        )
        st.info(result["recommendation"])
        st.caption(f"Status: {screening['status']}")


def show_candidate_history():
    st.header("Candidate history")
    candidates = get_all_candidates()
    if not candidates:
        st.info("No candidate records are available.")
        return

    data = pd.DataFrame(candidates).rename(columns={
        "candidate_name": "Candidate",
        "job_role": "Job Role",
        "experience_level": "Experience",
        "matched_skills": "Demonstrated Skills",
        "missing_skills": "Not Demonstrated",
        "recommendation": "Recommendation",
        "status": "Status",
        "created_at": "Created",
    })
    st.dataframe(
        data.drop(columns=["id"]),
        width="stretch",
        hide_index=True,
    )

    candidate_by_id = {row["id"]: row for row in candidates}
    candidate_id = st.selectbox(
        "Select candidate record",
        list(candidate_by_id),
        format_func=lambda value: (
            f"{candidate_by_id[value]['candidate_name']} "
            f"(#{value})"
        ),
        key="history_candidate",
    )
    selected = candidate_by_id[candidate_id]
    st.subheader(selected["candidate_name"])
    st.write(f"**Recommendation:** {selected['recommendation']}")
    st.plotly_chart(
        skill_gap_chart(
            selected["matched_skills"],
            selected["missing_skills"],
        ),
        width="stretch",
    )
    st.caption(
        "Skill counts describe reported resume evidence, not actual ability "
        "or hiring suitability."
    )

    current_status = selected["status"]
    status_index = (
        REVIEW_STATUSES.index(current_status)
        if current_status in REVIEW_STATUSES
        else 0
    )
    new_status = st.selectbox(
        "Recruiter status",
        REVIEW_STATUSES,
        index=status_index,
        key=f"candidate_status_{candidate_id}",
    )
    if st.button("Update status", key=f"update_status_{candidate_id}"):
        if update_status(candidate_id, new_status):
            st.success("Candidate status updated.")
            st.rerun()
        st.error("Candidate record was not found.")

    confirm_delete = st.checkbox(
        "Confirm permanent deletion of this candidate record",
        key=f"confirm_delete_{candidate_id}",
    )
    if st.button("Delete candidate", key=f"delete_candidate_{candidate_id}"):
        if not confirm_delete:
            st.warning("Confirm deletion before removing this record.")
        elif delete_candidate(candidate_id):
            st.success("Candidate record deleted.")
            st.rerun()
        else:
            st.error("Candidate record was not found.")


def show_interview_prep():
    st.header("Interview question generator")
    topics = [
        "Python",
        "SQL",
        "Excel",
        "Power BI",
        "Pandas",
        "NumPy",
        "Statistics",
        "Exploratory Data Analysis",
        "Data Visualization",
        "Business Analytics",
    ]
    with st.form("interview_question_form"):
        topic = st.selectbox("Topic", topics)
        difficulty = st.selectbox(
            "Difficulty",
            ["Beginner", "Intermediate", "Advanced"],
        )
        number = st.number_input(
            "Number of questions",
            min_value=1,
            max_value=10,
            value=5,
            step=1,
        )
        generate = st.form_submit_button("Generate questions")

    if generate:
        with st.spinner("Generating interview questions..."):
            questions = generate_interview_questions(
                topic,
                difficulty,
                int(number),
            )
        st.markdown(questions)


def main():
    st.set_page_config(
        page_title="DataHire AI",
        page_icon="📊",
        layout="wide",
    )
    st.markdown("""
        <style>
        .stApp {
            background-color: #0f172a;
        }
        [data-testid="stSidebar"] {
            background-color: #111827;
            border-right: 1px solid #334155;
        }
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, #1e293b, #172554);
            padding: 24px;
            border-radius: 15px;
            border: 1px solid #334155;
        }
        [data-testid="stMetricValue"] {
            color: #a5b4fc;
            font-weight: bold;
        }
        .stButton > button {
            background-color: #4f46e5;
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 20px;
        }
        </style>
    """, unsafe_allow_html=True)
    create_tables()

    st.sidebar.title("📊 DataHire AI")
    st.sidebar.caption("Recruitment Intelligence Platform")
    menu = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Job Requirements",
            "Screening",
            "History",
            "Interviews",
            "About",
        ],
        key="navigation",
    )
    st.title("DataHire AI")
    st.caption("Recruitment Intelligence Platform")

    if menu == "Dashboard":
        show_home()
    elif menu == "Job Requirements":
        show_job_requirements()
    elif menu == "Screening":
        show_resume_screening()
    elif menu == "History":
        show_candidate_history()
    elif menu == "Interviews":
        show_interview_prep()
    else:
        st.header("About DataHire AI")
        st.write(
            "DataHire AI extracts job-related information from PDF resumes "
            "and provides an evidence-based skills comparison to support "
            "recruiters. Interview questions are preparation aids. A human "
            "recruiter must make all hiring decisions."
        )


if __name__ == "__main__":
    main()

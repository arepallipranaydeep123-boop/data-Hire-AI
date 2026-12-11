from langchain_core.prompts import ChatPromptTemplate

from config import get_llm
from state import State


llm = get_llm(temperature=0)


def categorize_experience(state: State) -> State:
    prompt = ChatPromptTemplate.from_template(
        """
        Analyze the resume for relevant professional data analytics
        experience. Use these categories:
        Entry Level: 0-2 years
        Mid Level: 3-5 years
        Senior Level: more than 5 years
        Unknown: insufficient information

        Distinguish professional experience from internships and academic
        projects. Do not invent experience. Consider only job-relevant
        qualifications, and ignore personal characteristics unrelated to work.
        Return only one category name.

        RESUME:
        {resume}
        """
    )
    result = (prompt | llm).invoke({"resume": state["resume"]})
    experience_level = result.content.strip()
    valid_levels = {
        "entry level": "Entry Level",
        "mid level": "Mid Level",
        "senior level": "Senior Level",
        "unknown": "Unknown",
    }

    try:
        normalized_level = valid_levels[experience_level.lower()]
    except KeyError as exc:
        raise ValueError(
            f"Unexpected experience category from the model: {experience_level!r}"
        ) from exc

    return {"experience_level": normalized_level}


def assess_skill(state: State) -> State:
    prompt = ChatPromptTemplate.from_template(
        """
        You are an assistant supporting a human recruiter. Compare the
        candidate's resume with the job description using only evidence in
        those documents. Do not infer skills from unrelated experience or
        consider personal characteristics unrelated to the job.

        Classify the skill match as Strong Match, Partial Match, or Weak Match.
        Return exactly these four lines, with one-line values:
        Demonstrated Skills: comma-separated skills or None identified
        Required Skills Not Demonstrated: comma-separated skills or None identified
        Overall Skill Match: Strong Match, Partial Match, or Weak Match
        Reason: concise evidence-based explanation

        JOB DESCRIPTION:
        {job_description}

        CANDIDATE RESUME:
        {resume}
        """
    )
    result = (prompt | llm).invoke({
        "job_description": state["job_description"],
        "resume": state["resume"],
    })

    details = {}
    for line in result.content.strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            details[key.strip().lower()] = value.strip()

    required_fields = {
        "demonstrated skills",
        "required skills not demonstrated",
        "overall skill match",
        "reason",
    }
    missing_fields = required_fields.difference(details)
    if missing_fields:
        raise ValueError(
            "The model response is missing required fields: "
            + ", ".join(sorted(missing_fields))
        )

    match_levels = {
        "strong match": "Strong Match",
        "partial match": "Partial Match",
        "weak match": "Weak Match",
    }
    raw_match = details["overall skill match"]
    try:
        skill_match = match_levels[raw_match.lower()]
    except KeyError as exc:
        raise ValueError(
            f"Unexpected skill match category from the model: {raw_match!r}"
        ) from exc

    return {
        "matched_skills": details["demonstrated skills"],
        "missing_skills": details["required skills not demonstrated"],
        "skill_match": skill_match,
        "assessment_reason": details["reason"],
    }


def recruiter_review(state: State) -> State:
    return {
        "recommendation": (
            "Human recruiter review required. Treat the AI assessment as "
            "decision support, not a hiring decision."
        )
    }

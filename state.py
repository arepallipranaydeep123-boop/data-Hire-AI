from typing import TypedDict


class State(TypedDict, total=False):
    candidate_name: str
    resume: str
    job_description: str
    experience_level: str
    skill_match: str
    matched_skills: str
    missing_skills: str
    assessment_reason: str
    recommendation: str
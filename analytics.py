import pandas as pd
import plotly.express as px


def parse_skills(skills):
    if not skills:
        return []

    ignored = {
        "none",
        "not identified",
        "n/a",
        "unknown",
        "not applicable",
    }
    unique = {}
    for skill in skills.split(","):
        skill = skill.strip()
        if skill and skill.lower() not in ignored:
            unique[skill.lower()] = skill
    return list(unique.values())


def skill_gap_chart(matched_skills, missing_skills):
    coverage = pd.DataFrame({
        "Evidence category": ["Demonstrated", "Not demonstrated"],
        "Reported skills": [
            len(parse_skills(matched_skills)),
            len(parse_skills(missing_skills)),
        ],
    })
    chart = px.bar(
        coverage,
        x="Evidence category",
        y="Reported skills",
        title="Data Analyst Skill Coverage",
        text="Reported skills",
        color="Evidence category",
    )
    chart.update_layout(showlegend=False)
    return chart


def experience_chart(candidates):
    distribution = (
        candidates.groupby("Experience", as_index=False)
        .size()
        .rename(columns={"size": "Candidates"})
    )
    return px.bar(
        distribution,
        x="Experience",
        y="Candidates",
        title="Experience Distribution",
        color="Experience",
    )


def review_status_chart(candidates):
    distribution = (
        candidates.groupby("Status", as_index=False)
        .size()
        .rename(columns={"size": "Candidates"})
    )
    return px.bar(
        distribution,
        x="Status",
        y="Candidates",
        title="Recruiter Review Status",
        color="Status",
    )

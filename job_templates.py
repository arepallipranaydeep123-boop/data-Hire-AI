DATA_ANALYST_SKILLS = [
    "Python",
    "SQL",
    "Microsoft Excel",
    "Power BI or Tableau",
    "Pandas",
    "NumPy",
    "Data Cleaning",
    "Exploratory Data Analysis",
    "Statistics",
    "Data Visualization",
]

PREFERRED_SKILLS = [
    "Machine Learning",
    "PostgreSQL",
    "Git",
    "Business Analytics",
]


def generate_job_description(experience: str) -> str:
    return f"""Job Title: Data Analyst
Experience Required: {experience}

Required Skills:
{", ".join(DATA_ANALYST_SKILLS)}

Preferred Skills:
{", ".join(PREFERRED_SKILLS)}

Responsibilities:
- Collect, clean, and validate datasets.
- Perform exploratory data analysis and apply statistical methods.
- Build clear visualizations and communicate data-driven findings.
- Support business decisions with accurate, reproducible analysis.
"""

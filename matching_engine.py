
import re


# Skill dictionary used by our first NLP version
SKILL_DICTIONARY = [
    "python",
    "java",
    "c++",
    "c",
    "javascript",
    "html",
    "css",
    "sql",
    "mysql",
    "mongodb",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "natural language processing",
    "nlp",
    "data science",
    "data analysis",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "flask",
    "django",
    "fastapi",
    "rest api",
    "git",
    "github",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "power bi",
    "excel",
    "communication",
    "problem solving",
    "teamwork"
]


def clean_text(text):
    """Convert text to lowercase and normalize spaces."""

    text = text.lower()
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def find_skills(text):
    """Identify known skills present in a piece of text."""

    text = clean_text(text)

    found_skills = []

    for skill in SKILL_DICTIONARY:

        # Match whole terms rather than partial words
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.append(skill)

    return sorted(set(found_skills))


def compare_skills(resume_text, required_skills, preferred_skills):
    """Compare candidate skills against job requirements."""

    candidate_skills = find_skills(resume_text)

    required = [
        skill.strip().lower()
        for skill in required_skills.split(",")
        if skill.strip()
    ]

    preferred = [
        skill.strip().lower()
        for skill in preferred_skills.split(",")
        if skill.strip()
    ]

    matched_required = [
        skill for skill in required
        if skill in candidate_skills
    ]

    missing_required = [
        skill for skill in required
        if skill not in candidate_skills
    ]

    matched_preferred = [
        skill for skill in preferred
        if skill in candidate_skills
    ]

    missing_preferred = [
        skill for skill in preferred
        if skill not in candidate_skills
    ]

    required_score = (
        len(matched_required) / len(required) * 100
        if required else 0
    )

    preferred_score = (
        len(matched_preferred) / len(preferred) * 100
        if preferred else 0
    )

    # Required skills receive greater importance
    if required and preferred:
        overall_score = (
            required_score * 0.75
            + preferred_score * 0.25
        )

    elif required:
        overall_score = required_score

    elif preferred:
        overall_score = preferred_score

    else:
        overall_score = 0

    return {
        "candidate_skills": candidate_skills,
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "missing_preferred": missing_preferred,
        "required_score": round(required_score, 2),
        "preferred_score": round(preferred_score, 2),
        "overall_score": round(overall_score, 2)
    }


from typing import Dict, List
import re

from rapidfuzz import fuzz


SKILL_ALIASES: Dict[str, str] = {
    "reactjs": "react",
    "react.js": "react",
    "angularjs": "angular",
    "vuejs": "vue",
    "vue.js": "vue",
    "nextjs": "next.js",
    "nodejs": "node.js",
    "node": "node.js",
    "expressjs": "express",
    "express.js": "express",
    "springboot": "spring boot",
    "golang": "go",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "nlp": "natural language processing",
    "cv": "computer vision",
    "k8s": "kubernetes",
    "sklearn": "scikit-learn",
    "postgres": "postgresql",
    "dotnet": ".net",
    "tailwindcss": "tailwind",
    "amazon web services": "aws",
    "google cloud": "gcp",
    "pyspark": "spark",
    "huggingface": "hugging face",
}

GENERIC_KEYWORDS = {
    "develop", "developing", "development",
    "build", "building", "built",
    "maintain", "maintaining", "maintenance",
    "integrate", "integrating", "integration",
    "experience", "candidate", "responsibilities",
    "work", "working", "ability", "knowledge",
    "looking", "seeking", "required", "preferred",
    "the candidate", "a candidate",
    "web applications", "backend apis",
    "frontend interfaces", "databases",
    "full stack developer", "a full stack developer",
    "developer", "engineer", "programmer",
    "software developer", "software engineer",
    "job", "role", "position",
}

TECHNICAL_SKILLS = {
    "python", "java", "javascript", "typescript",
    "c++", "c#", "go", "golang", "php", "ruby",
    "react", "angular", "vue", "next.js",
    "node.js", "express", "django", "flask", "fastapi",
    "html", "css", "sql", "mysql", "postgresql",
    "mongodb", "redis", "sqlite",
    "aws", "azure", "gcp", "docker", "kubernetes",
    "git", "github", "linux",
    "rest api", "rest apis", "graphql",
    "machine learning", "deep learning",
    "artificial intelligence", "natural language processing",
    "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "spark",
}


def normalize_skill(skill: str) -> str:
    cleaned = re.sub(r"\s+", " ", str(skill).strip().lower())
    return SKILL_ALIASES.get(cleaned, cleaned)


def clean_jd_keywords(keywords: List[str]) -> List[str]:
    """Remove generic phrases and duplicate keywords."""
    cleaned = []
    seen = set()

    for keyword in keywords:
        if not isinstance(keyword, str):
            continue

        value = re.sub(r"\s+", " ", keyword.strip())
        normalized = normalize_skill(value)

        if not normalized:
            continue

        if normalized in GENERIC_KEYWORDS:
            continue

        if normalized in seen:
            continue

        if len(normalized) <= 2 and normalized not in TECHNICAL_SKILLS:
            continue

        seen.add(normalized)
        cleaned.append(value)

    return cleaned


def extract_known_technical_skills(jd_text: str) -> List[str]:
    """Find known technical terms explicitly present in the JD."""
    text = jd_text.lower()
    found = []

    for skill in TECHNICAL_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"

        if re.search(pattern, text):
            found.append(skill)

    return sorted(found)


def fuzzy_match_keywords(
    resume_keywords: List[str],
    jd_keywords: List[str],
    threshold: int = 80,
) -> Dict[str, List[str]]:
    resume_normalized = {
        normalize_skill(kw): kw
        for kw in resume_keywords
        if isinstance(kw, str) and kw.strip()
    }

    jd_normalized = {
        normalize_skill(kw): kw
        for kw in clean_jd_keywords(jd_keywords)
    }

    matched = []
    missing = []

    for jd_canon, jd_original in jd_normalized.items():
        if jd_canon in resume_normalized:
            matched.append(jd_original)
            continue

        best_score = max(
            (
                fuzz.ratio(jd_canon, resume_canon)
                for resume_canon in resume_normalized
                if abs(len(jd_canon) - len(resume_canon)) <= 3
            ),
            default=0,
        )

        if best_score >= threshold:
            matched.append(jd_original)
        else:
            missing.append(jd_original)

    return {
        "matched": sorted(matched),
        "missing": missing,
    }

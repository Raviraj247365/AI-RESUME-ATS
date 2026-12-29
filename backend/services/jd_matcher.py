
from typing import List, Dict, Optional

import spacy
from rapidfuzz import fuzz

from backend.utils.matching import (
    clean_jd_keywords,
    extract_known_technical_skills,
    fuzzy_match_keywords,
    normalize_skill,
)


def calculate_semantic_similarity(
    resume_text: str, jd_text: str, embedder=None
) -> float:
    """Semantic embeddings are disabled on the free-tier backend."""
    return 0.0


def _combine_resume_terms(
    resume_keywords: Optional[List[str]] = None,
    resume_skills: Optional[List[str]] = None,
) -> List[str]:
    """Combine and deduplicate resume keywords and skills."""
    combined = []
    seen = set()

    for term in (resume_keywords or []) + (resume_skills or []):
        if not isinstance(term, str) or not term.strip():
            continue

        normalized = normalize_skill(term)

        if normalized and normalized not in seen:
            seen.add(normalized)
            combined.append(term.strip())

    return combined


def identify_matched_keywords(
    resume_keywords: List[str],
    jd_keywords: List[str],
    resume_skills: Optional[List[str]] = None,
) -> List[str]:
    resume_terms = _combine_resume_terms(resume_keywords, resume_skills)
    cleaned_jd = clean_jd_keywords(jd_keywords)

    result = fuzzy_match_keywords(
        resume_terms, cleaned_jd, threshold=80
    )
    return result["matched"]


def identify_missing_keywords(
    resume_keywords: List[str],
    jd_keywords: List[str],
    top_n: int = 15,
    resume_skills: Optional[List[str]] = None,
) -> List[str]:
    resume_terms = _combine_resume_terms(resume_keywords, resume_skills)
    cleaned_jd = clean_jd_keywords(jd_keywords)

    result = fuzzy_match_keywords(
        resume_terms, cleaned_jd, threshold=80
    )
    return result["missing"][:top_n]


def analyze_skills_gap(
    resume_skills: List[str],
    jd_text: str,
    nlp: Optional[spacy.Language] = None,
) -> List[str]:
    """Compare technical skills in the JD with resume skills."""
    jd_skills = extract_known_technical_skills(jd_text)

    resume_normalized = {
        normalize_skill(skill)
        for skill in (resume_skills or [])
        if isinstance(skill, str) and skill.strip()
    }

    gap = []

    for jd_skill in jd_skills:
        jd_norm = normalize_skill(jd_skill)

        if jd_norm in resume_normalized:
            continue

        best_score = max(
            (
                fuzz.ratio(jd_norm, resume_norm)
                for resume_norm in resume_normalized
                if abs(len(jd_norm) - len(resume_norm)) <= 3
            ),
            default=0,
        )

        if best_score < 80:
            gap.append(jd_skill)

    return sorted(gap)[:20]


def calculate_match_percentage(
    resume_keywords: List[str],
    jd_keywords: List[str],
    semantic_similarity: float = 0.0,
    resume_skills: Optional[List[str]] = None,
) -> float:
    """Calculate keyword overlap using both resume skills and keywords."""
    cleaned_jd = clean_jd_keywords(jd_keywords)

    if not cleaned_jd:
        return 0.0

    matched = identify_matched_keywords(
        resume_keywords, cleaned_jd, resume_skills
    )

    keyword_overlap = len(matched) / len(cleaned_jd)

    return float(max(0.0, min(keyword_overlap * 100.0, 100.0)))


def compare_resume_with_jd(
    resume_text: str,
    resume_keywords: List[str],
    resume_skills: List[str],
    jd_text: str,
    jd_keywords: List[str],
    embedder=None,
    nlp: spacy.Language = None,
) -> Dict:
    semantic_similarity = calculate_semantic_similarity(
        resume_text, jd_text, embedder
    )

    all_jd_keywords = clean_jd_keywords(
        list(jd_keywords or [])
        + extract_known_technical_skills(jd_text)
    )

    resume_terms = _combine_resume_terms(
        resume_keywords, resume_skills
    )

    matched_keywords = identify_matched_keywords(
        resume_terms, all_jd_keywords
    )

    missing_keywords = identify_missing_keywords(
        resume_terms, all_jd_keywords
    )

    skills_gap = analyze_skills_gap(
        resume_skills, jd_text, nlp
    )

    match_percentage = calculate_match_percentage(
        resume_terms,
        all_jd_keywords,
        semantic_similarity,
    )

    return {
        "match_percentage": match_percentage,
        "semantic_similarity": semantic_similarity,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "skills_gap": skills_gap,
    }

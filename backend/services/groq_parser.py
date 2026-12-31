
import os
import json
import logging
import re
import time
from typing import Dict, Optional

from groq import Groq, RateLimitError


logger = logging.getLogger("ats_resume_scorer")

GROQ_MODEL = "openai/gpt-oss-120b"

_client = None


# --------------------------------------------------
# GROQ CLIENT
# --------------------------------------------------

def _get_client() -> Groq:
    global _client

    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY environment variable not set"
            )

        _client = Groq(
            api_key=api_key,
            max_retries=0,
        )

    return _client


# --------------------------------------------------
# GROQ API CALL WITH RATE-LIMIT RETRIES
# --------------------------------------------------

def _call_groq(
    client: Groq,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 3072,
) -> str:

    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    },
                ],
                temperature=0.0,
                max_tokens=max_tokens,
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError(
                    "Groq returned an empty response"
                )

            return content.strip()

        except RateLimitError as exc:

            if attempt == 2:
                logger.error(
                    "Groq rate limit exceeded after retries."
                )
                raise

            delay = 2.0

            response = getattr(exc, "response", None)

            if response is not None:
                retry_after = response.headers.get(
                    "retry-after"
                )

                if retry_after:
                    try:
                        delay = float(retry_after)
                    except (ValueError, TypeError):
                        pass

            match = re.search(
                r"try again in ([\d.]+)\s*(ms|s)",
                str(exc),
                re.IGNORECASE,
            )

            if match:
                amount = float(match.group(1))

                if match.group(2).lower() == "ms":
                    delay = amount / 1000
                else:
                    delay = amount

            delay = min(max(delay + 0.5, 1.0), 30.0)

            logger.warning(
                "Groq rate limit reached. "
                "Retrying in %.1f seconds.",
                delay,
            )

            time.sleep(delay)

    raise RuntimeError(
        "Groq request failed after retries"
    )


# --------------------------------------------------
# RESUME PROMPTS
# --------------------------------------------------

RESUME_SYSTEM_PROMPT = (
    "You are a resume parser. Extract information from the resume "
    "and return ONLY a valid JSON object. No explanation, no markdown."
)


RESUME_USER_PROMPT = """Extract the following from this resume and return as JSON:
{{
  "name": "full name",
  "email": "email address",
  "phone": "phone number",
  "linkedin": "LinkedIn URL if present, otherwise null",
  "github": "GitHub URL if present, otherwise null",
  "professional_summary": "the full text of the Summary, Profile, About Me, Objective, or Professional Summary section at the top of the resume. Copy the ENTIRE paragraph exactly as written. If no such section exists, return an empty string.",
  "skills": ["list", "of", "skills"],
  "experience": [
    {{
      "job_title": "",
      "company": "",
      "start_date": "",
      "end_date": "",
      "duration_months": 0,
      "description": ""
    }}
  ],
  "education": [
    {{
      "degree": "",
      "institution": "",
      "year": ""
    }}
  ],
  "certifications": ["list of certifications"],
  "projects": [
    {{
      "title": "project name",
      "description": "what the project does and how it was built",
      "technologies": ["tech", "used"]
    }}
  ],
  "action_verbs": ["strong action verbs used in bullet points, e.g. developed, implemented, designed"],
  "keywords": ["important keywords and phrases from the resume for ATS matching"]
}}

Important instructions:
- For duration_months, calculate the number of months between start_date and end_date. If end_date is "Present" or "Current", calculate from start_date to now.
- For skills, extract ALL technical and soft skills mentioned anywhere in the resume.
- For action_verbs, find verbs that start bullet points or describe achievements.
- For keywords, extract noun phrases and technical terms relevant to ATS matching.
- Return ONLY valid JSON. No markdown code fences, no explanation.

Resume Text:
{raw_text}"""


# --------------------------------------------------
# JSON PARSER
# --------------------------------------------------

def _try_parse_json(text: str) -> Optional[dict]:

    if not isinstance(text, str):
        return None

    cleaned = text.strip()

    if cleaned.startswith("```"):

        first_newline = (
            cleaned.index("\n")
            if "\n" in cleaned
            else len(cleaned)
        )

        cleaned = cleaned[first_newline + 1:]

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

        cleaned = cleaned.strip()

    try:
        result = json.loads(cleaned)

        if isinstance(result, dict):
            return result

        return None

    except json.JSONDecodeError:
        return None


# --------------------------------------------------
# RESUME PARSER
# --------------------------------------------------

def parse_resume(raw_text: str) -> Dict:

    client = _get_client()

    prompt = RESUME_USER_PROMPT.format(
        raw_text=raw_text
    )

    raw_response = _call_groq(
        client,
        RESUME_SYSTEM_PROMPT,
        prompt,
        max_tokens=3072,
    )

    result = _try_parse_json(raw_response)

    if result is not None:
        return _validate_resume_result(result)

    logger.warning(
        "Groq resume parse returned invalid JSON. Retrying."
    )

    strict_prompt = (
        "Your previous response was not valid JSON. "
        "Return ONLY a valid raw JSON object. "
        "No markdown, explanation or code fences.\n\n"
        + prompt
    )

    raw_response = _call_groq(
        client,
        RESUME_SYSTEM_PROMPT,
        strict_prompt,
        max_tokens=3072,
    )

    result = _try_parse_json(raw_response)

    if result is not None:
        return _validate_resume_result(result)

    raise ValueError(
        "Groq returned unparseable resume response: "
        + raw_response[:500]
    )


# --------------------------------------------------
# JOB DESCRIPTION PROMPTS
# --------------------------------------------------

JD_SYSTEM_PROMPT = (
    "You are a job description parser. Extract information and "
    "return ONLY a valid JSON object. No explanation, no markdown."
)


JD_USER_PROMPT = """Extract the following from this job description and return as JSON:
{{
  "job_title": "",
  "required_skills": ["list of must-have skills"],
  "preferred_skills": ["list of nice-to-have skills"],
  "experience_required": "",
  "education_required": "",
  "key_responsibilities": ["list of responsibilities"],
  "keywords": ["important keywords and phrases for ATS matching"]
}}

Important instructions:
- required_skills: skills explicitly stated as required or must-have.
- preferred_skills: skills stated as preferred, nice-to-have, or bonus.
- keywords: extract ALL important terms an ATS system would match against,
  including skills, technologies, certifications, and domain terms.
- Return ONLY valid JSON. No markdown code fences, no explanation.

Job Description Text:
{raw_text}"""


# --------------------------------------------------
# JOB DESCRIPTION PARSER
# --------------------------------------------------

def parse_job_description(raw_text: str) -> Dict:

    client = _get_client()

    prompt = JD_USER_PROMPT.format(
        raw_text=raw_text
    )

    raw_response = _call_groq(
        client,
        JD_SYSTEM_PROMPT,
        prompt,
        max_tokens=1200,
    )

    result = _try_parse_json(raw_response)

    if result is not None:
        return _validate_jd_result(result)

    logger.warning(
        "Groq JD parse returned invalid JSON. Retrying."
    )

    strict_prompt = (
        "Your previous response was not valid JSON. "
        "Return ONLY a valid raw JSON object. "
        "No markdown, explanation or code fences.\n\n"
        + prompt
    )

    raw_response = _call_groq(
        client,
        JD_SYSTEM_PROMPT,
        strict_prompt,
        max_tokens=1200,
    )

    result = _try_parse_json(raw_response)

    if result is not None:
        return _validate_jd_result(result)

    raise ValueError(
        "Groq returned unparseable JD response: "
        + raw_response[:500]
    )


# --------------------------------------------------
# JD RESULT VALIDATION
# --------------------------------------------------

def _validate_jd_result(result: dict) -> dict:

    defaults = {
        "job_title": "",
        "required_skills": [],
        "preferred_skills": [],
        "experience_required": "",
        "education_required": "",
        "key_responsibilities": [],
        "keywords": [],
    }

    for key, default in defaults.items():

        if key not in result or result[key] is None:
            result[key] = default

        if (
            isinstance(default, list)
            and not isinstance(result[key], list)
        ):
            result[key] = default

    return result


# --------------------------------------------------
# RESUME RESULT VALIDATION
# --------------------------------------------------

def _validate_resume_result(result: dict) -> dict:

    defaults = {
        "name": "",
        "email": None,
        "phone": None,
        "linkedin": None,
        "github": None,
        "professional_summary": "",
        "skills": [],
        "experience": [],
        "education": [],
        "certifications": [],
        "projects": [],
        "action_verbs": [],
        "keywords": [],
    }

    for key, default in defaults.items():

        if key not in result or result[key] is None:
            result[key] = default

        if (
            isinstance(default, list)
            and not isinstance(result[key], list)
        ):
            result[key] = default

    # Validate experience entries
    for exp in result.get("experience", []):

        if not isinstance(exp, dict):
            continue

        exp.setdefault("job_title", "")
        exp.setdefault("company", "")
        exp.setdefault("start_date", "")
        exp.setdefault("end_date", "")
        exp.setdefault("duration_months", 0)
        exp.setdefault("description", "")

        try:
            exp["duration_months"] = int(
                exp["duration_months"]
            )
        except (ValueError, TypeError):
            exp["duration_months"] = 0

    # Validate project entries
    for proj in result.get("projects", []):

        if not isinstance(proj, dict):
            continue

        proj.setdefault("title", "")
        proj.setdefault("description", "")
        proj.setdefault("technologies", [])

        if not isinstance(proj["technologies"], list):
            proj["technologies"] = []

    return result

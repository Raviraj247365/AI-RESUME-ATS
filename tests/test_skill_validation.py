from backend.services.ats_scorer import (
    _skill_matches,
    validate_skills_with_projects,
)


def test_java_does_not_match_javascript():
    assert _skill_matches("Java", "JavaScript developer", None, 0.6)[0] is False


def test_sql_does_not_match_nosql():
    assert _skill_matches("SQL", "NoSQL database", None, 0.6)[0] is False


def test_react_matches_react_js():
    assert _skill_matches("React", "Built with React.js", None, 0.6)[0] is True


def test_skills_validate_from_project_and_experience():
    result = validate_skills_with_projects(
        skills=["Python", "Java", "SQL", "React", "Docker"],
        projects=[
            {
                "title": "Resume Analyzer",
                "description": "Built using Python, React and SQL database.",
            }
        ],
        experience_entries=[
            {
                "job_title": "Backend Developer",
                "company": "ABC Technologies",
                "description": "Worked with Java and Docker.",
            }
        ],
        embedder=None,
    )

    assert len(result["validated_skills"]) == 5
    assert result["unvalidated_skills"] == []
    assert result["validation_percentage"] == 1.0
    assert result["validation_score"] == 15.0


def test_false_positives_remain_unvalidated():
    result = validate_skills_with_projects(
        skills=["Java", "SQL", "React"],
        projects=[
            {
                "title": "Frontend Project",
                "description": "Used JavaScript and NoSQL database.",
            },
            {
                "title": "UI Project",
                "description": "Built interface using React.js.",
            },
        ],
        experience_entries=[],
        embedder=None,
    )

    assert [item["skill"] for item in result["validated_skills"]] == ["React"]
    assert result["unvalidated_skills"] == ["Java", "SQL"]

def test_titles_and_company_names_alone_do_not_validate_skills():
    result = validate_skills_with_projects(
        skills=["Python", "SQL"],
        projects=[
            {
                "title": "Python SQL Dashboard",
                "description": "Created monthly business reports.",
            }
        ],
        experience_entries=[
            {
                "job_title": "Python Developer",
                "company": "SQL Analytics",
                "description": "Coordinated client requests.",
            }
        ],
        embedder=None,
    )

    assert result["validated_skills"] == []
    assert result["unvalidated_skills"] == ["Python", "SQL"]
    assert result["validation_percentage"] == 0.0

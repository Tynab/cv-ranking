from __future__ import annotations

from datetime import datetime

from app.services.scoring import (
    DOMAIN_TERMS,
    KNOWN_SKILLS,
    extract_candidate_years,
    extract_employment_years,
    extract_known_terms,
    extract_years,
    rank_candidates,
    requirement_status,
)

JAVA_JD = """Java Developer

Requirements:
- 5+ years Java
- Spring
"""


def test_skills_match_whole_words_only():
    skills = extract_known_terms("Built UIs in JavaScript with a MySQL backend", KNOWN_SKILLS)
    assert "javascript" in skills
    assert "java" not in skills
    assert "mysql" in skills


def test_specific_database_implies_sql():
    assert "sql" in extract_known_terms("Tuned PostgreSQL queries", KNOWN_SKILLS)


def test_domain_terms_do_not_match_inside_words():
    assert extract_known_terms("three years building chrome extensions", DOMAIN_TERMS) == []
    assert extract_known_terms("Worked on an HR platform", DOMAIN_TERMS) == ["hr"]


def test_node_spellings_are_normalized():
    assert extract_known_terms("Wrote services in NodeJS", KNOWN_SKILLS) == ["node.js"]


def test_age_is_not_read_as_experience():
    assert extract_years("Nguyen Van A, 32 years old") is None
    assert extract_years("25 tuổi") is None
    assert extract_years("Graduated 2 years ago") is None
    assert extract_years("32 years old, 4 years of experience with Python") == 4
    assert extract_years("3 năm kinh nghiệm") == 3


def test_employment_years_from_date_ranges_skip_education():
    cv = """Tran B
EXPERIENCE
Backend Engineer, Acme 03/2019 - present
Developer, Foo Jan 2016 - Dec 2018
EDUCATION
Bachelor of Computer Science 2012 - 2016
"""
    # 03/2019 to 12/2026 is 94 months, 2016 to 2018 is 36 months: 130 months = 10 full years.
    assert extract_employment_years(cv, today=datetime(2026, 12, 15)) == 10


def test_overlapping_ranges_are_not_counted_twice():
    cv = "Company A 2018 - 2020\nCompany B 2019 - 2020\n"
    assert extract_employment_years(cv, today=datetime(2026, 1, 1)) == 3


def test_candidate_years_takes_the_larger_signal():
    assert extract_candidate_years("5 years of experience\nAcme 2024 - 2025") == 5


def test_requirement_missing_when_named_skill_absent():
    check = requirement_status("5+ years Java", "Frontend developer, 6 years with JavaScript")
    assert check.status == "missing"


def test_requirement_partial_when_years_unknown():
    check = requirement_status("5+ years Java", "Java developer")
    assert check.status == "partial"


def test_javascript_cv_does_not_qualify_for_java_role():
    cv = "Le C\nFrontend developer, 34 years old, JavaScript, spring festival volunteer\n"
    candidate = rank_candidates(JAVA_JD, [("js.txt", cv)]).candidates[0]
    assert candidate.qualified is False
    assert candidate.overall_score <= 59
    assert candidate.recommendation == "not_match"


def test_java_cv_with_dated_experience_qualifies():
    cv = "Pham D\nExperience\nJava engineer at Acme 2015 - present, Spring Boot microservices\n"
    candidate = rank_candidates(JAVA_JD, [("java.txt", cv)]).candidates[0]
    assert candidate.qualified is True
    statuses = {check.requirement: check.status for check in candidate.must_have_checks}
    assert statuses["5+ years Java"] == "met"

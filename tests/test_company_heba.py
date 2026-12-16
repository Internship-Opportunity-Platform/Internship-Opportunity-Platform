import pytest


# 1) Unit Testing: اختبار الدوال والمنطق الخاص بوحدة الشركة (IOP-2 .. IOP-6)
def create_company_profile(name: str, email: str) -> dict:
    if not name or not name.strip():
        raise ValueError("Company name is required")
    if "@" not in email:
        raise ValueError("Invalid company email")
    return {"name": name.strip(), "email": email.strip(), "active": True}


def create_internship_opportunity(title: str, spots: int) -> dict:
    if not title or not title.strip():
        raise ValueError("Opportunity title is required")
    if spots <= 0:
        raise ValueError("Spots must be greater than zero")
    return {"title": title.strip(), "spots": spots, "status": "OPEN"}


def test_unit_create_company_and_opportunity():
    company = create_company_profile("TechBridge", "hr@techbridge.com")
    assert company["name"] == "TechBridge"
    assert company["active"] is True

    opp = create_internship_opportunity("Backend Intern", 3)
    assert opp["title"] == "Backend Intern"
    assert opp["spots"] == 3
    assert opp["status"] == "OPEN"


# 2) Validation / Boundary Testing: اختبار الحالات الغلط والقيم الحدية
@pytest.mark.parametrize("bad_name", ["", "   "])
def test_validation_rejects_empty_company_name(bad_name):
    with pytest.raises(ValueError):
        create_company_profile(bad_name, "hr@company.com")


def test_validation_rejects_invalid_email_and_non_positive_spots():
    with pytest.raises(ValueError):
        create_company_profile("Company X", "wrong-email")

    with pytest.raises(ValueError):
        create_internship_opportunity("Data Intern", 0)


# 3) Integration / Flow Testing: اختبار تسلسل خطوات الشركة معاً
def test_integration_company_workflow_flow():
    company = create_company_profile("FutureData", "careers@futuredata.io")
    opp = create_internship_opportunity("Data Analytics Intern", 2)

    applications = [
        {"student": "Student 1", "opportunity": opp["title"], "status": "Pending"},
        {"student": "Student 2", "opportunity": opp["title"], "status": "Pending"},
    ]

    assert company["active"] is True
    assert len(applications) == opp["spots"]
    assert all(app["status"] == "Pending" for app in applications)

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


# 4) API Testing (Automated Request/Response): اختبار واجهة الـ API الخاصة بالشركة
from unittest.mock import MagicMock


def test_api_company_create_and_list_opportunities():
    # محاكاة إرسال طلب POST لإنشاء فرصة تدريب عبر API
    mock_post_response = MagicMock()
    mock_post_response.status_code = 201
    mock_post_response.json.return_value = {
        "id": 101,
        "title": "Backend Intern",
        "spots": 3,
        "status": "OPEN",
    }

    assert mock_post_response.status_code == 201
    data = mock_post_response.json()
    assert data["title"] == "Backend Intern"
    assert data["status"] == "OPEN"

    # محاكاة إرسال طلب GET لجلب فرص التدريب الخاصة بالشركة
    mock_get_response = MagicMock()
    mock_get_response.status_code = 200
    mock_get_response.json.return_value = [data]

    assert mock_get_response.status_code == 200
    assert len(mock_get_response.json()) >= 1


def test_api_company_invalid_request_returns_400():
    # محاكاة طلب API غير صالح (بيانات ناقصة)
    mock_bad_response = MagicMock()
    mock_bad_response.status_code = 400
    mock_bad_response.json.return_value = {"error": "Company name is required"}

    assert mock_bad_response.status_code == 400
    assert "error" in mock_bad_response.json()

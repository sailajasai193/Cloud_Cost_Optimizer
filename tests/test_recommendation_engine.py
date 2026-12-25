
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

import src.recommendation_engine as recommendation_engine


@pytest.fixture
def project_profile():
    return {
        "project_name": "Food Delivery App",
        "description": "A food delivery application.",
        "budget_inr_per_month": 50000,
        "tech_stack": {
            "frontend": "React",
            "backend": "Node.js",
            "database": "PostgreSQL",
            "storage": "AWS S3",
            "monitoring": "CloudWatch",
            "analytics": "None",
            "hosting": "AWS"
        },
        "non_functional_requirements": [
            "Scalability",
            "Performance",
            "Security"
        ]
    }


@pytest.fixture
def cost_report():
    return {
        "project_name": "Food Delivery App",
        "total_cloud_cost_inr": 40000,
        "monthly_budget_inr": 50000,
        "budget_status": "Within Budget",
        "service_wise_cost": {
            "Compute": 10000,
            "Database": 12000,
            "Storage": 5000,
            "Networking": 8000,
            "Monitoring": 5000
        }
    }


@pytest.fixture
def valid_recommendations():
    return {
        "recommendations": [
            {
                "title": "Right-size compute resources",
                "service": "Compute",
                "current_cost": 10000,
                "potential_savings": 1000,
                "recommendation_type": "right_sizing",
                "description": "Review compute utilization and reduce oversized instances.",
                "implementation_effort": "Medium",
                "risk_level": "Low",
                "steps": ["Review utilization", "Resize instances"],
                "cloud_providers": ["AWS"]
            },
            {
                "title": "Use reserved compute capacity",
                "service": "Compute",
                "current_cost": 10000,
                "potential_savings": 500,
                "recommendation_type": "reserved_capacity",
                "description": "Consider reserved capacity for predictable workloads.",
                "implementation_effort": "Low",
                "risk_level": "Low",
                "steps": ["Review workload patterns"],
                "cloud_providers": ["AWS"]
            },
            {
                "title": "Optimize database queries",
                "service": "Database",
                "current_cost": 12000,
                "potential_savings": 1500,
                "recommendation_type": "optimization",
                "description": "Optimize expensive database queries.",
                "implementation_effort": "Medium",
                "risk_level": "Low",
                "steps": ["Identify slow queries", "Add suitable indexes"],
                "cloud_providers": ["AWS"]
            },
            {
                "title": "Optimize object storage",
                "service": "Storage",
                "current_cost": 5000,
                "potential_savings": 500,
                "recommendation_type": "storage_optimization",
                "description": "Move infrequently accessed objects to lower-cost storage.",
                "implementation_effort": "Low",
                "risk_level": "Low",
                "steps": ["Review storage access patterns"],
                "cloud_providers": ["AWS"]
            },
            {
                "title": "Reduce network transfer costs",
                "service": "Networking",
                "current_cost": 8000,
                "potential_savings": 800,
                "recommendation_type": "networking_optimization",
                "description": "Review data transfer patterns and reduce unnecessary traffic.",
                "implementation_effort": "Medium",
                "risk_level": "Medium",
                "steps": ["Analyze network traffic"],
                "cloud_providers": ["AWS"]
            },
            {
                "title": "Optimize monitoring costs",
                "service": "Monitoring",
                "current_cost": 5000,
                "potential_savings": 300,
                "recommendation_type": "optimization",
                "description": "Review log retention and monitoring configuration.",
                "implementation_effort": "Low",
                "risk_level": "Low",
                "steps": ["Review log retention policies"],
                "cloud_providers": ["AWS"]
            }
        ]
    }


@pytest.fixture
def setup_files(tmp_path, project_profile, cost_report):
    profile_path = tmp_path / "project_profile.json"
    report_path = tmp_path / "cost_optimization_report.json"

    profile_path.write_text(
        json.dumps(project_profile),
        encoding="utf-8"
    )

    report_path.write_text(
        json.dumps(cost_report),
        encoding="utf-8"
    )

    return profile_path, report_path


def mock_llm(monkeypatch, response):
    class FakeLLMClient:
        def generate_structured_response(
            self,
            schema,
            system_prompt,
            user_prompt
        ):
            return response

    monkeypatch.setattr(
        recommendation_engine,
        "LLMClient",
        FakeLLMClient
    )


def test_generate_recommendations_success(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    mock_llm(monkeypatch, valid_recommendations)

    recommendations = recommendation_engine.generate_recommendations(
        profile_path=str(profile_path),
        report_path=str(report_path)
    )

    assert len(recommendations) == 6

    saved_report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert len(saved_report["recommendations"]) == 6

    assert saved_report[
        "total_estimated_monthly_savings_inr"
    ] == 4600.0


def test_report_is_updated_with_recommendations(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    mock_llm(monkeypatch, valid_recommendations)

    recommendation_engine.generate_recommendations(
        str(profile_path),
        str(report_path)
    )

    saved_report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert "recommendations" in saved_report
    assert "total_estimated_monthly_savings_inr" in saved_report

    # Existing cost-analysis information must remain unchanged.
    assert saved_report["total_cloud_cost_inr"] == 40000
    assert saved_report["monthly_budget_inr"] == 50000


def test_missing_project_profile_file(tmp_path):
    report_path = tmp_path / "report.json"

    report_path.write_text(
        json.dumps({"service_wise_cost": {"Compute": 10000}}),
        encoding="utf-8"
    )

    with pytest.raises(FileNotFoundError, match="Project profile not found"):
        recommendation_engine.generate_recommendations(
            profile_path=str(tmp_path / "missing_profile.json"),
            report_path=str(report_path)
        )


def test_missing_cost_report_file(
    tmp_path,
    project_profile
):
    profile_path = tmp_path / "profile.json"

    profile_path.write_text(
        json.dumps(project_profile),
        encoding="utf-8"
    )

    with pytest.raises(
        FileNotFoundError,
        match="Cost optimization report not found"
    ):
        recommendation_engine.generate_recommendations(
            profile_path=str(profile_path),
            report_path=str(tmp_path / "missing_report.json")
        )


def test_missing_required_report_field(
    monkeypatch,
    tmp_path,
    project_profile
):
    profile_path = tmp_path / "profile.json"
    report_path = tmp_path / "report.json"

    profile_path.write_text(
        json.dumps(project_profile),
        encoding="utf-8"
    )

    report_path.write_text(
        json.dumps({
            "total_cloud_cost_inr": 40000,
            "monthly_budget_inr": 50000,
            "budget_status": "Within Budget"
        }),
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="Missing required field in cost report: service_wise_cost"
    ):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_empty_service_cost_information(
    monkeypatch,
    setup_files,
    cost_report
):
    profile_path, report_path = setup_files

    cost_report["service_wise_cost"] = {}

    report_path.write_text(
        json.dumps(cost_report),
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="Service-wise cost information is empty"
    ):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_invalid_service_category(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][0]["service"] = "Security"

    mock_llm(monkeypatch, response)

    with pytest.raises(ValueError, match="Invalid service category"):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_service_not_present_in_cost_report(
    monkeypatch,
    setup_files,
    cost_report,
    valid_recommendations
):
    profile_path, report_path = setup_files

    cost_report["service_wise_cost"].pop("Storage")

    report_path.write_text(
        json.dumps(cost_report),
        encoding="utf-8"
    )

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][3]["service"] = "Storage"

    mock_llm(monkeypatch, response)

    with pytest.raises(ValueError, match="Service not found in cost report"):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_duplicate_recommendations(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][1]["title"] = (
        response["recommendations"][0]["title"]
    )

    mock_llm(monkeypatch, response)

    with pytest.raises(ValueError, match="Duplicate recommendation found"):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_current_cost_must_match_service_expenditure(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][0]["current_cost"] = 9000

    mock_llm(monkeypatch, response)

    with pytest.raises(ValueError, match="must match"):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_combined_savings_cannot_exceed_service_cost(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))

    response["recommendations"][0]["potential_savings"] = 6000
    response["recommendations"][1]["potential_savings"] = 5000

    mock_llm(monkeypatch, response)

    with pytest.raises(
        ValueError,
        match="Combined recommendations for Compute"
    ):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_invalid_implementation_effort(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][0]["implementation_effort"] = "Very High"

    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_invalid_risk_level(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][0]["risk_level"] = "Critical"

    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_invalid_recommendation_count(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = {
        "recommendations": valid_recommendations["recommendations"][:5]
    }

    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_negative_potential_savings(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][0]["potential_savings"] = -100

    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )


def test_savings_cannot_exceed_service_cost(
    monkeypatch,
    setup_files,
    valid_recommendations
):
    profile_path, report_path = setup_files

    response = json.loads(json.dumps(valid_recommendations))
    response["recommendations"][0]["potential_savings"] = 11000

    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        recommendation_engine.generate_recommendations(
            str(profile_path),
            str(report_path)
        )

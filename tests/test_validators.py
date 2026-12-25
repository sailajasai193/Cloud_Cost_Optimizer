
import pytest
from pydantic import ValidationError

from src.validators import (
    ProjectProfile,
    BillingRecordsOutput,
    RecommendationsOutput,
    CostAnalysis,
    CostOptimizationReport,
    validate_project_profile,
    validate_billing_records,
    validate_recommendations,
    validate_cost_analysis,
    validate_cost_optimization_report,
)


# ------------------------------------------------
# Sample test data
# ------------------------------------------------

def sample_project_profile():
    return {
        "project_name": "Food Delivery App",
        "description": "A food delivery application",
        "budget_inr_per_month": 50000,
        "tech_stack": {
            "frontend": "React",
            "backend": "Node.js",
            "database": "PostgreSQL",
            "storage": "AWS S3",
            "monitoring": "CloudWatch",
            "analytics": "Google Analytics",
            "hosting": "AWS"
        },
        "non_functional_requirements": [
            "Scalability",
            "Security",
            "Performance"
        ]
    }


def sample_billing_record(index=1):
    return {
        "month": "2026-12",
        "service": "Compute",
        "provider": "AWS",
        "resource_id": f"resource-{index}",
        "region": "ap-south-1",
        "usage_type": "EC2 Instance",
        "usage_quantity": 100,
        "unit": "hours",
        "cost_inr": 1000,
        "description": "Compute resource usage"
    }


def sample_billing_records():
    return {
        "records": [
            sample_billing_record(i)
            for i in range(1, 13)
        ]
    }


def sample_recommendation():
    return {
        "title": "Right-size EC2 instances",
        "service": "Compute",
        "current_cost": 10000,
        "potential_savings": 2000,
        "recommendation_type": "right_sizing",
        "description": "Use appropriately sized instances.",
        "implementation_effort": "medium",
        "risk_level": "low",
        "steps": [
            "Analyze resource utilization",
            "Select suitable instance sizes"
        ],
        "cloud_providers": ["AWS"]
    }


def sample_recommendations():
    return {
        "recommendations": [
            {
                **sample_recommendation(),
                "title": f"Recommendation {i}"
            }
            for i in range(1, 7)
        ]
    }


def sample_cost_analysis():
    return {
        "total_monthly_cost": 40000,
        "budget": 50000,
        "budget_variance": -10000,
        "budget_utilization_percentage": 80,
        "service_costs": {
            "Compute": 20000,
            "Database": 10000,
            "Storage": 5000,
            "Networking": 3000,
            "Monitoring": 2000
        },
        "provider_costs": {
            "AWS": 40000
        },
        "high_cost_services": {
            "Compute": 20000
        },
        "is_over_budget": False
    }


def sample_cost_optimization_report():
    return {
        "project_name": "Food Delivery App",
        "analysis": sample_cost_analysis(),
        "recommendations": sample_recommendations()["recommendations"],
        "summary": {
            "total_potential_savings": 12000,
            "savings_percentage": 30,
            "recommendations_count": 6,
            "high_impact_recommendations": 2
        }
    }


# ------------------------------------------------
# 1. Project Profile Tests
# ------------------------------------------------

def test_valid_project_profile():
    profile = validate_project_profile(
        sample_project_profile()
    )

    assert profile.project_name == "Food Delivery App"
    assert profile.budget_inr_per_month == 50000
    assert profile.tech_stack.backend == "Node.js"


def test_project_profile_budget_conversion():
    data = sample_project_profile()
    data["budget_inr_per_month"] = "₹50,000"

    profile = validate_project_profile(data)

    assert profile.budget_inr_per_month == 50000


def test_project_profile_missing_description():
    data = sample_project_profile()
    del data["description"]

    with pytest.raises(ValidationError):
        validate_project_profile(data)


def test_project_profile_negative_budget():
    data = sample_project_profile()
    data["budget_inr_per_month"] = -1000

    with pytest.raises(ValidationError):
        validate_project_profile(data)


# ------------------------------------------------
# 2. Billing Record Tests
# ------------------------------------------------

def test_valid_billing_records():
    result = validate_billing_records(
        sample_billing_records()
    )

    assert len(result.records) == 12
    assert result.records[0].provider == "AWS"


def test_billing_records_below_minimum_count():
    data = {
        "records": [
            sample_billing_record(i)
            for i in range(1, 5)
        ]
    }

    with pytest.raises(ValidationError):
        validate_billing_records(data)


def test_billing_records_duplicate_resource_ids():
    data = sample_billing_records()
    data["records"][1]["resource_id"] = (
        data["records"][0]["resource_id"]
    )

    with pytest.raises(ValidationError):
        validate_billing_records(data)


def test_billing_record_invalid_month():
    data = sample_billing_records()
    data["records"][0]["month"] = "2026-15"

    with pytest.raises(ValidationError):
        validate_billing_records(data)


def test_billing_record_negative_cost():
    data = sample_billing_records()
    data["records"][0]["cost_inr"] = -500

    with pytest.raises(ValidationError):
        validate_billing_records(data)


# ------------------------------------------------
# 3. Recommendation Tests
# ------------------------------------------------

def test_valid_recommendations():
    result = validate_recommendations(
        sample_recommendations()
    )

    assert len(result.recommendations) == 6


def test_recommendation_effort_normalization():
    data = sample_recommendations()
    data["recommendations"][0]["implementation_effort"] = " MEDIUM "

    result = validate_recommendations(data)

    assert (
        result.recommendations[0].implementation_effort
        == "medium"
    )


def test_recommendation_invalid_effort():
    data = sample_recommendations()
    data["recommendations"][0]["implementation_effort"] = "urgent"

    with pytest.raises(ValidationError):
        validate_recommendations(data)


def test_recommendation_savings_exceed_current_cost():
    data = sample_recommendations()
    data["recommendations"][0]["potential_savings"] = 15000

    with pytest.raises(ValidationError):
        validate_recommendations(data)


def test_recommendations_below_minimum_count():
    data = {
        "recommendations": [
            sample_recommendation()
            for _ in range(3)
        ]
    }

    with pytest.raises(ValidationError):
        validate_recommendations(data)


# ------------------------------------------------
# 4. Cost Analysis Tests
# ------------------------------------------------

def test_valid_cost_analysis():
    result = validate_cost_analysis(
        sample_cost_analysis()
    )

    assert result.total_monthly_cost == 40000
    assert result.budget == 50000
    assert result.is_over_budget is False


def test_cost_analysis_negative_total():
    data = sample_cost_analysis()
    data["total_monthly_cost"] = -1000

    with pytest.raises(ValidationError):
        validate_cost_analysis(data)


# ------------------------------------------------
# 5. Cost Optimization Report Tests
# ------------------------------------------------

def test_valid_cost_optimization_report():
    result = validate_cost_optimization_report(
        sample_cost_optimization_report()
    )

    assert result.project_name == "Food Delivery App"
    assert len(result.recommendations) == 6
    assert result.summary.total_potential_savings == 12000


def test_cost_optimization_report_missing_summary():
    data = sample_cost_optimization_report()
    del data["summary"]

    with pytest.raises(ValidationError):
        validate_cost_optimization_report(data)


import json
from pathlib import Path
from unittest.mock import patch

import pytest

from cost_optimizer import run_complete_analysis


@pytest.fixture
def project_description(tmp_path):
    path = tmp_path / "project_description.txt"

    path.write_text(
        """
        Project Name: Food Delivery App

        Build a food delivery platform where customers
        can browse restaurants, order food and track deliveries.

        Monthly Cloud Budget: INR 50000

        Tech Stack:
        Frontend: React
        Backend: Node.js
        Database: PostgreSQL
        Hosting: AWS

        Requirements:
        Scalability, security, performance and reliability.
        """,
        encoding="utf-8",
    )

    return path


def test_complete_pipeline_success(project_description, tmp_path):
    """
    Verify that the complete pipeline executes successfully.
    """

    profile_path = tmp_path / "project_profile.json"
    billing_path = tmp_path / "mock_billing.json"
    report_path = tmp_path / "cost_optimization_report.json"

    mock_profile = {
        "project_name": "Food Delivery App",
        "description": "Food delivery platform",
        "budget_inr_per_month": 50000,
        "tech_stack": {
            "frontend": "React",
            "backend": "Node.js",
            "database": "PostgreSQL",
            "storage": None,
            "monitoring": None,
            "analytics": None,
            "hosting": "AWS",
        },
        "non_functional_requirements": [
            "Scalability",
            "Security",
            "Performance",
        ],
    }

    mock_billing = {
        "records": [
            {
                "month": "2026-12",
                "service": "Compute",
                "provider": "AWS",
                "resource_id": f"resource-{i}",
                "region": "ap-south-1",
                "usage_type": "OnDemand",
                "usage_quantity": 10,
                "unit": "hours",
                "cost_inr": 1000,
                "description": "Compute usage",
            }
            for i in range(12)
        ]
    }

    mock_recommendations = {
        "recommendations": [
            {
                "title": f"Optimization {i}",
                "service": "Compute",
                "current_cost": 12000,
                "potential_savings": 100,
                "recommendation_type": "optimization",
                "description": "Optimize compute resources",
                "effort": "Low",
                "risk": "Low",
                "steps": ["Analyze usage", "Optimize resources"],
                "cloud_providers": ["AWS"],
            }
            for i in range(6)
        ]
    }

    with patch(
        "cost_optimizer.extract_project_profile"
    ) as mock_extract, patch(
        "cost_optimizer.generate_billing_records"
    ) as mock_billing_generator, patch(
        "cost_optimizer.analyze_cloud_costs"
    ) as mock_analyzer, patch(
        "cost_optimizer.generate_recommendations"
    ) as mock_recommendation_generator:

        def extract_side_effect(*args, **kwargs):
            profile_path.write_text(
                json.dumps(mock_profile),
                encoding="utf-8",
            )

        def billing_side_effect(*args, **kwargs):
            billing_path.write_text(
                json.dumps(mock_billing),
                encoding="utf-8",
            )

        def analysis_side_effect(*args, **kwargs):
            report = {
                "project_name": "Food Delivery App",
                "billing_month": "2026-12",
                "cloud_provider": "AWS",
                "monthly_budget_inr": 50000,
                "total_cloud_cost_inr": 12000,
                "remaining_budget_inr": 38000,
                "budget_utilization_percentage": 24,
                "budget_status": "Within Budget",
                "highest_cost_service": "Compute",
                "service_wise_cost": {
                    "Compute": 12000,
                },
            }

            report_path.write_text(
                json.dumps(report),
                encoding="utf-8",
            )

        def recommendation_side_effect(*args, **kwargs):
            report = json.loads(
                report_path.read_text(encoding="utf-8")
            )

            report["recommendations"] = (
                mock_recommendations["recommendations"]
            )

            report["total_estimated_monthly_savings_inr"] = 600

            report_path.write_text(
                json.dumps(report),
                encoding="utf-8",
            )

        mock_extract.side_effect = extract_side_effect
        mock_billing_generator.side_effect = billing_side_effect
        mock_analyzer.side_effect = analysis_side_effect
        mock_recommendation_generator.side_effect = (
            recommendation_side_effect
        )

        run_complete_analysis()

        mock_extract.assert_called_once()
        mock_billing_generator.assert_called_once()
        mock_analyzer.assert_called_once()
        mock_recommendation_generator.assert_called_once()

    assert profile_path.exists()
    assert billing_path.exists()
    assert report_path.exists()

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert report["project_name"] == "Food Delivery App"
    assert report["total_cloud_cost_inr"] == 12000
    assert report["budget_status"] == "Within Budget"
    assert len(report["recommendations"]) == 6
    assert report["total_estimated_monthly_savings_inr"] == 600


def test_pipeline_stops_when_profile_extraction_fails(capsys):
    """
    Verify that later pipeline stages are not executed
    if profile extraction fails.
    """

    with patch(
        "cost_optimizer.extract_project_profile",
        side_effect=RuntimeError("Profile extraction failed"),
    ) as mock_extract, patch(
        "cost_optimizer.generate_billing_records"
    ) as mock_billing, patch(
        "cost_optimizer.analyze_cloud_costs"
    ) as mock_analyzer, patch(
        "cost_optimizer.generate_recommendations"
    ) as mock_recommendations:

        run_complete_analysis()

        captured = capsys.readouterr()

        assert "Analysis failed: Profile extraction failed" in captured.out

        mock_extract.assert_called_once()
        mock_billing.assert_not_called()
        mock_analyzer.assert_not_called()
        mock_recommendations.assert_not_called()


def test_pipeline_stops_when_billing_generation_fails(capsys):
    """
    Verify that analysis and recommendations are not executed
    if billing generation fails.
    """

    with patch(
        "cost_optimizer.extract_project_profile"
    ) as mock_extract, patch(
        "cost_optimizer.generate_billing_records",
        side_effect=RuntimeError("Billing generation failed"),
    ) as mock_billing, patch(
        "cost_optimizer.analyze_cloud_costs"
    ) as mock_analyzer, patch(
        "cost_optimizer.generate_recommendations"
    ) as mock_recommendations:

        run_complete_analysis()

        captured = capsys.readouterr()

        assert "Analysis failed: Billing generation failed" in captured.out

        mock_extract.assert_called_once()
        mock_billing.assert_called_once()
        mock_analyzer.assert_not_called()
        mock_recommendations.assert_not_called()


def test_pipeline_stops_when_cost_analysis_fails(capsys):
    """
    Verify that recommendations are not generated
    if cost analysis fails.
    """

    with patch(
        "cost_optimizer.extract_project_profile"
    ) as mock_extract, patch(
        "cost_optimizer.generate_billing_records"
    ) as mock_billing, patch(
        "cost_optimizer.analyze_cloud_costs",
        side_effect=RuntimeError("Cost analysis failed"),
    ) as mock_analyzer, patch(
        "cost_optimizer.generate_recommendations"
    ) as mock_recommendations:

        run_complete_analysis()

        captured = capsys.readouterr()

        assert "Analysis failed: Cost analysis failed" in captured.out

        mock_extract.assert_called_once()
        mock_billing.assert_called_once()
        mock_analyzer.assert_called_once()
        mock_recommendations.assert_not_called()

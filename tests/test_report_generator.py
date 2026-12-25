import json
from pathlib import Path

import pytest

from src.report_generator import generate_html_report


@pytest.fixture
def sample_report():
    return {
        "project_name": "Food Delivery App",
        "billing_month": "2026-12",
        "cloud_provider": "AWS",
        "monthly_budget_inr": 50000,
        "total_cloud_cost_inr": 41000,
        "remaining_budget_inr": 9000,
        "budget_utilization_percentage": 82,
        "budget_status": "Within Budget",
        "highest_cost_service": "Compute",
        "service_wise_cost": {
            "Compute": 16000,
            "Database": 12000,
            "Storage": 5000,
            "Networking": 6000,
            "Monitoring": 2000,
        },
        "total_estimated_monthly_savings_inr": 5000,
        "recommendations": [
            {
                "title": "Optimize Compute Resources",
                "service": "Compute",
                "description": "Use appropriately sized instances.",
                "recommendation_type": "right_sizing",
                "effort": "Low",
                "risk": "Low",
                "potential_savings": 2000,
                "steps": [
                    "Analyze CPU utilization.",
                    "Identify underutilized instances.",
                    "Resize the instances.",
                ],
                "cloud_providers": ["AWS"],
            }
        ],
    }


@pytest.fixture
def report_file(tmp_path, sample_report):
    path = tmp_path / "cost_report.json"

    path.write_text(
        json.dumps(sample_report),
        encoding="utf-8",
    )

    return path


def test_html_report_generated_successfully(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    result = generate_html_report(
        report_path=report_file,
        output_path=output_path,
    )

    assert output_path.exists()
    assert result == str(output_path)


def test_generated_report_contains_project_details(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "Food Delivery App" in html
    assert "2026-12" in html
    assert "AWS" in html


def test_generated_report_contains_summary_values(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "₹41,000.00" in html
    assert "₹50,000.00" in html
    assert "₹9,000.00" in html
    assert "82.00%" in html
    assert "₹5,000.00" in html
    assert "Within Budget" in html
    assert "Compute" in html


def test_generated_report_contains_service_costs(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "Service-wise Cost Breakdown" in html
    assert "Database" in html
    assert "Storage" in html
    assert "Networking" in html
    assert "Monitoring" in html
    assert "₹16,000.00" in html


def test_generated_report_contains_recommendations(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "Cost Optimization Recommendations" in html
    assert "Optimize Compute Resources" in html
    assert "Use appropriately sized instances." in html
    assert "right_sizing" in html
    assert "₹2,000.00" in html


def test_generated_report_contains_effort_and_risk(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "Low" in html
    assert "Implementation Steps" in html
    assert "Analyze CPU utilization." in html
    assert "Identify underutilized instances." in html
    assert "AWS" in html


def test_output_directory_created_automatically(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "reports" / "monthly" / "report.html"

    generate_html_report(report_file, output_path)

    assert output_path.exists()


def test_missing_report_file_raises_error(tmp_path):
    missing_file = tmp_path / "missing.json"
    output_path = tmp_path / "report.html"

    with pytest.raises(FileNotFoundError):
        generate_html_report(missing_file, output_path)

    assert not output_path.exists()


def test_empty_recommendations_display_fallback_message(
    report_file,
    sample_report,
    tmp_path,
):
    sample_report["recommendations"] = []

    report_file.write_text(
        json.dumps(sample_report),
        encoding="utf-8",
    )

    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "No recommendations are available yet." in html


def test_html_special_characters_are_escaped(
    report_file,
    sample_report,
    tmp_path,
):
    sample_report["project_name"] = "<script>alert('test')</script>"
    sample_report["service_wise_cost"] = {
        "<script>service</script>": 1000
    }

    report_file.write_text(
        json.dumps(sample_report),
        encoding="utf-8",
    )

    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "<script>alert('test')</script>" not in html
    assert "&lt;script&gt;" in html


def test_zero_total_cost_does_not_cause_division_error(
    report_file,
    sample_report,
    tmp_path,
):
    sample_report["total_cloud_cost_inr"] = 0
    sample_report["service_wise_cost"] = {
        "Compute": 0
    }

    report_file.write_text(
        json.dumps(sample_report),
        encoding="utf-8",
    )

    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert output_path.exists()
    assert "0.00%" in html


def test_report_contains_footer(
    report_file,
    tmp_path,
):
    output_path = tmp_path / "report.html"

    generate_html_report(report_file, output_path)

    html = output_path.read_text(encoding="utf-8")

    assert "AI-Powered Cloud Cost Optimizer" in html
    assert "synthetic" in html
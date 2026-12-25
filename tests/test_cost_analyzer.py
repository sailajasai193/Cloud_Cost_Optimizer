
import json
import pytest

from src.cost_analyzer import analyze_cloud_costs


# ------------------------------------------------
# Helper functions for test data
# ------------------------------------------------

def create_profile(budget=50000):
    return {
        "project_name": "Food Delivery App",
        "description": "A food delivery application",
        "budget_inr_per_month": budget,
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
            "Security"
        ]
    }


def create_billing_records():
    costs = [
        ("Compute", 10000),
        ("Compute", 5000),
        ("Database", 8000),
        ("Database", 4000),
        ("Storage", 3000),
        ("Storage", 2000),
        ("Networking", 4000),
        ("Networking", 2000),
        ("Monitoring", 1000),
        ("Monitoring", 500),
        ("Compute", 1000),
        ("Database", 500)
    ]

    records = []

    for index, (service, cost) in enumerate(costs, start=1):
        records.append({
            "month": "2026-12",
            "service": service,
            "provider": "AWS",
            "resource_id": f"resource-{index}",
            "region": "ap-south-1",
            "usage_type": "Cloud resource usage",
            "usage_quantity": 100,
            "unit": "hours",
            "cost_inr": cost,
            "description": f"{service} resource usage"
        })

    return {"records": records}


def prepare_test_files(
    tmp_path,
    budget=50000,
    billing_data=None
):
    profile_path = tmp_path / "project_profile.json"
    billing_path = tmp_path / "mock_billing.json"
    output_path = tmp_path / "reports" / "cost_report.json"

    with profile_path.open("w", encoding="utf-8") as file:
        json.dump(create_profile(budget), file)

    if billing_data is None:
        billing_data = create_billing_records()

    with billing_path.open("w", encoding="utf-8") as file:
        json.dump(billing_data, file)

    return profile_path, billing_path, output_path


def run_analysis(tmp_path, budget=50000, billing_data=None):
    profile_path, billing_path, output_path = prepare_test_files(
        tmp_path,
        budget,
        billing_data
    )

    report = analyze_cloud_costs(
        profile_path=str(profile_path),
        billing_path=str(billing_path),
        output_path=str(output_path)
    )

    return report, output_path


# ------------------------------------------------
# 1. Basic Cost Calculation Tests
# ------------------------------------------------

def test_total_cloud_cost(tmp_path):
    report, _ = run_analysis(tmp_path)

    assert report["total_cloud_cost_inr"] == 41000.0


def test_service_wise_cost_calculation(tmp_path):
    report, _ = run_analysis(tmp_path)

    expected_costs = {
        "Compute": 16000.0,
        "Database": 12500.0,
        "Storage": 5000.0,
        "Networking": 6000.0,
        "Monitoring": 1500.0
    }

    assert report["service_wise_cost"] == expected_costs


def test_highest_cost_service(tmp_path):
    report, _ = run_analysis(tmp_path)

    assert report["highest_cost_service"] == "Compute"


# ------------------------------------------------
# 2. Budget Calculation Tests
# ------------------------------------------------

def test_budget_utilization(tmp_path):
    report, _ = run_analysis(tmp_path)

    assert report["budget_utilization_percentage"] == 82.0


def test_remaining_budget(tmp_path):
    report, _ = run_analysis(tmp_path)

    assert report["remaining_budget_inr"] == 9000.0


def test_budget_difference(tmp_path):
    report, _ = run_analysis(tmp_path)

    assert report["budget_difference_inr"] == -9000.0


@pytest.mark.parametrize(
    "budget, expected_status, expected_utilization",
    [
        (50000, "Within Budget", 82.0),
        (41000, "Budget Fully Utilized", 100.0),
        (30000, "Over Budget", 136.67)
    ]
)
def test_budget_status(
    tmp_path,
    budget,
    expected_status,
    expected_utilization
):
    report, _ = run_analysis(tmp_path, budget=budget)

    assert report["budget_status"] == expected_status
    assert (
        report["budget_utilization_percentage"]
        == expected_utilization
    )


# ------------------------------------------------
# 3. Report Generation Tests
# ------------------------------------------------

def test_report_file_created(tmp_path):
    report, output_path = run_analysis(tmp_path)

    assert output_path.exists()

    with output_path.open("r", encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report == report


def test_report_contains_project_details(tmp_path):
    report, _ = run_analysis(tmp_path)

    assert report["project_name"] == "Food Delivery App"
    assert report["billing_month"] == "2026-12"
    assert report["cloud_provider"] == "AWS"


# ------------------------------------------------
# 4. Error Handling Tests
# ------------------------------------------------

def test_missing_project_profile(tmp_path):
    billing_path = tmp_path / "mock_billing.json"
    output_path = tmp_path / "report.json"

    with pytest.raises(FileNotFoundError):
        analyze_cloud_costs(
            profile_path=str(tmp_path / "missing_profile.json"),
            billing_path=str(billing_path),
            output_path=str(output_path)
        )


def test_missing_billing_file(tmp_path):
    profile_path = tmp_path / "project_profile.json"

    with profile_path.open("w", encoding="utf-8") as file:
        json.dump(create_profile(), file)

    with pytest.raises(FileNotFoundError):
        analyze_cloud_costs(
            profile_path=str(profile_path),
            billing_path=str(tmp_path / "missing_billing.json"),
            output_path=str(tmp_path / "report.json")
        )


def test_missing_monthly_budget(tmp_path):
    profile_path, billing_path, output_path = prepare_test_files(
        tmp_path,
        budget=None
    )

    with pytest.raises(ValueError, match="budget is missing"):
        analyze_cloud_costs(
            str(profile_path),
            str(billing_path),
            str(output_path)
        )


def test_zero_monthly_budget(tmp_path):
    profile_path, billing_path, output_path = prepare_test_files(
        tmp_path,
        budget=0
    )

    with pytest.raises(ValueError, match="greater than zero"):
        analyze_cloud_costs(
            str(profile_path),
            str(billing_path),
            str(output_path)
        )


def test_multiple_billing_months(tmp_path):
    billing_data = create_billing_records()
    billing_data["records"][1]["month"] = "2026-11"

    profile_path, billing_path, output_path = prepare_test_files(
        tmp_path,
        billing_data=billing_data
    )

    with pytest.raises(ValueError, match="multiple billing months"):
        analyze_cloud_costs(
            str(profile_path),
            str(billing_path),
            str(output_path)
        )


def test_multiple_cloud_providers(tmp_path):
    billing_data = create_billing_records()
    billing_data["records"][1]["provider"] = "Azure"

    profile_path, billing_path, output_path = prepare_test_files(
        tmp_path,
        billing_data=billing_data
    )

    with pytest.raises(ValueError, match="multiple cloud providers"):
        analyze_cloud_costs(
            str(profile_path),
            str(billing_path),
            str(output_path)
        )

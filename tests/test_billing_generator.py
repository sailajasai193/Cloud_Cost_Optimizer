
import json
from datetime import datetime as RealDateTime

import pytest
from pydantic import ValidationError

import src.billing_generator as billing_generator


@pytest.fixture
def project_profile():
    return {
        "project_name": "Food Delivery App",
        "description": "An online food delivery application.",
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
def valid_billing_records():
    services = [
        "Compute",
        "Database",
        "Storage",
        "Networking",
        "Monitoring"
    ]

    records = []

    for index in range(12):
        service = services[index % len(services)]

        records.append({
            "month": "2026-12",
            "service": service,
            "provider": "AWS",
            "resource_id": f"resource-{index + 1}",
            "region": "ap-south-1",
            "usage_type": "Monthly Usage",
            "usage_quantity": 100 + index,
            "unit": "Hours",
            "cost_inr": 1000 + (index * 100),
            "description": f"Synthetic {service} billing record"
        })

    return {"records": records}


@pytest.fixture
def setup_profile(tmp_path, project_profile):
    profile_path = tmp_path / "project_profile.json"

    profile_path.write_text(
        json.dumps(project_profile),
        encoding="utf-8"
    )

    output_path = tmp_path / "output" / "mock_billing.json"

    return profile_path, output_path


def mock_datetime(monkeypatch):
    class FixedDateTime:
        @classmethod
        def now(cls):
            return RealDateTime(2026, 12, 25)

    monkeypatch.setattr(
        billing_generator,
        "datetime",
        FixedDateTime
    )


def mock_llm(monkeypatch, response):
    class FakeLLMClient:
        def generate_structured_response(
            self,
            schema,
            system_prompt,
            user_prompt
        ):
            assert "2026-12" in user_prompt
            assert "Food Delivery App" in user_prompt

            return response

    monkeypatch.setattr(
        billing_generator,
        "LLMClient",
        FakeLLMClient
    )


def test_generate_billing_records_success(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, valid_billing_records)

    result = billing_generator.generate_billing_records(
        profile_path=str(profile_path),
        output_path=str(output_path)
    )

    assert len(result["records"]) == 12
    assert output_path.exists()


def test_billing_records_saved_correctly(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, valid_billing_records)

    result = billing_generator.generate_billing_records(
        str(profile_path),
        str(output_path)
    )

    saved_data = json.loads(
        output_path.read_text(encoding="utf-8")
    )

    assert saved_data == result
    assert len(saved_data["records"]) == 12


def test_output_directory_created(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, valid_billing_records)

    assert not output_path.parent.exists()

    billing_generator.generate_billing_records(
        str(profile_path),
        str(output_path)
    )

    assert output_path.parent.exists()
    assert output_path.exists()


def test_missing_project_profile(tmp_path):
    with pytest.raises(
        FileNotFoundError,
        match="Project profile not found"
    ):
        billing_generator.generate_billing_records(
            profile_path=str(tmp_path / "missing.json"),
            output_path=str(tmp_path / "billing.json")
        )


def test_invalid_project_profile(
    monkeypatch,
    tmp_path
):
    profile_path = tmp_path / "profile.json"

    profile_path.write_text(
        json.dumps({
            "project_name": "Food Delivery App",
            "budget_inr_per_month": -1000
        }),
        encoding="utf-8"
    )

    with pytest.raises(ValidationError):
        billing_generator.generate_billing_records(
            profile_path=str(profile_path),
            output_path=str(tmp_path / "billing.json")
        )


def test_billing_month_matches_current_month(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, valid_billing_records)

    result = billing_generator.generate_billing_records(
        str(profile_path),
        str(output_path)
    )

    assert all(
        record["month"] == "2026-12"
        for record in result["records"]
    )


def test_wrong_billing_month(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = json.loads(json.dumps(valid_billing_records))
    response["records"][0]["month"] = "2026-11"

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(
        ValueError,
        match="requested billing month"
    ):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_duplicate_resource_ids(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = json.loads(json.dumps(valid_billing_records))
    response["records"][1]["resource_id"] = (
        response["records"][0]["resource_id"]
    )

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_empty_resource_id(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = json.loads(json.dumps(valid_billing_records))
    response["records"][0]["resource_id"] = "   "

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(
        ValueError,
        match="Resource IDs cannot be empty"
    ):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_multiple_cloud_providers(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = json.loads(json.dumps(valid_billing_records))
    response["records"][1]["provider"] = "Azure"

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(
        ValueError,
        match="exactly one cloud provider"
    ):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_missing_service_category(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = json.loads(json.dumps(valid_billing_records))

    for record in response["records"]:
        if record["service"] == "Monitoring":
            record["service"] = "Compute"

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(
        ValueError,
        match="Missing service categories"
    ):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_billing_records_below_minimum_count(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = {
        "records": valid_billing_records["records"][:11]
    }

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_negative_billing_cost(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    response = json.loads(json.dumps(valid_billing_records))
    response["records"][0]["cost_inr"] = -500

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, response)

    with pytest.raises(ValidationError):
        billing_generator.generate_billing_records(
            str(profile_path),
            str(output_path)
        )


def test_total_billing_cost(
    monkeypatch,
    setup_profile,
    valid_billing_records
):
    profile_path, output_path = setup_profile

    mock_datetime(monkeypatch)
    mock_llm(monkeypatch, valid_billing_records)

    result = billing_generator.generate_billing_records(
        str(profile_path),
        str(output_path)
    )

    expected_total = sum(
        record["cost_inr"]
        for record in valid_billing_records["records"]
    )

    actual_total = sum(
        record["cost_inr"]
        for record in result["records"]
    )

    assert actual_total == expected_total

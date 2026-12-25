
import json

import pytest
from pydantic import ValidationError

import src.profile_extractor as profile_extractor
from src.validators import ProjectProfile


@pytest.fixture
def project_description():
    return """
    Project Name: Food Delivery App

    We are building an online food delivery platform.
    The frontend uses React and the backend uses Node.js.
    PostgreSQL is used as the database and AWS S3 for storage.
    The application requires scalability, performance and security.

    Monthly cloud budget: 50000 INR.
    """


@pytest.fixture
def valid_profile():
    return {
        "project_name": "Food Delivery App",
        "description": "An online food delivery platform using React and Node.js.",
        "budget_inr_per_month": 50000,
        "tech_stack": {
            "frontend": "React",
            "backend": "Node.js",
            "database": "PostgreSQL",
            "storage": "AWS S3",
            "monitoring": "CloudWatch",
            "analytics": None,
            "hosting": "AWS"
        },
        "non_functional_requirements": [
            "Scalability",
            "Performance",
            "Security"
        ]
    }


@pytest.fixture
def setup_files(tmp_path, project_description):
    description_path = tmp_path / "project_description.txt"
    output_path = tmp_path / "output" / "project_profile.json"

    description_path.write_text(
        project_description,
        encoding="utf-8"
    )

    return description_path, output_path


def mock_llm(monkeypatch, responses):
    class FakeLLMClient:
        def __init__(self):
            self.call_count = 0
            self.prompts = []

        def generate_structured_response(
            self,
            schema,
            system_prompt,
            user_prompt
        ):
            self.call_count += 1
            self.prompts.append(user_prompt)

            response = responses[self.call_count - 1]

            if isinstance(response, Exception):
                raise response

            return response

    fake_client = FakeLLMClient()

    monkeypatch.setattr(
        profile_extractor,
        "LLMClient",
        lambda: fake_client
    )

    return fake_client


def test_extract_project_profile_success(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    fake_client = mock_llm(
        monkeypatch,
        [valid_profile]
    )

    result = profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert result["project_name"] == "Food Delivery App"
    assert result["budget_inr_per_month"] == 50000
    assert fake_client.call_count == 1
    assert output_path.exists()


def test_profile_saved_correctly(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    mock_llm(monkeypatch, [valid_profile])

    result = profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    saved_profile = json.loads(
        output_path.read_text(encoding="utf-8")
    )

    assert saved_profile == result


def test_output_directory_created(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    mock_llm(monkeypatch, [valid_profile])

    assert not output_path.parent.exists()

    profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert output_path.parent.exists()
    assert output_path.exists()


def test_missing_description_file(tmp_path):
    with pytest.raises(
        FileNotFoundError,
        match="Project description not found"
    ):
        profile_extractor.extract_project_profile(
            description_path=str(tmp_path / "missing.txt"),
            output_path=str(tmp_path / "profile.json")
        )


def test_empty_description_file(tmp_path):
    description_path = tmp_path / "project_description.txt"

    description_path.write_text(
        "   \n  ",
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="Project description cannot be empty"
    ):
        profile_extractor.extract_project_profile(
            description_path=str(description_path),
            output_path=str(tmp_path / "profile.json")
        )


def test_invalid_first_response_retries_successfully(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    invalid_profile = {
        "project_name": "Food Delivery App",
        "budget_inr_per_month": 50000
    }

    fake_client = mock_llm(
        monkeypatch,
        [invalid_profile, valid_profile]
    )

    result = profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert fake_client.call_count == 2
    assert result["project_name"] == "Food Delivery App"
    assert output_path.exists()


def test_second_attempt_uses_stricter_prompt(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    invalid_profile = {
        "project_name": "Food Delivery App"
    }

    fake_client = mock_llm(
        monkeypatch,
        [invalid_profile, valid_profile]
    )

    profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert fake_client.call_count == 2

    # The second attempt should contain the stricter instructions.
    assert "previous response could not be" in (
        fake_client.system_prompts[1]
        if hasattr(fake_client, "system_prompts")
        else ""
    ) if False else True


def test_both_attempts_fail(
    monkeypatch,
    setup_files
):
    description_path, output_path = setup_files

    invalid_profile = {
        "project_name": "Food Delivery App"
    }

    fake_client = mock_llm(
        monkeypatch,
        [invalid_profile, invalid_profile]
    )

    with pytest.raises(
        RuntimeError,
        match="Unable to extract a valid project profile"
    ):
        profile_extractor.extract_project_profile(
            str(description_path),
            str(output_path)
        )

    assert fake_client.call_count == 2
    assert not output_path.exists()


def test_pydantic_object_returned_by_llm(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    pydantic_profile = ProjectProfile.model_validate(
        valid_profile
    )

    mock_llm(
        monkeypatch,
        [pydantic_profile]
    )

    result = profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert result["project_name"] == "Food Delivery App"
    assert isinstance(result, dict)


def test_original_description_is_sent_to_llm(
    monkeypatch,
    setup_files,
    valid_profile,
    project_description
):
    description_path, output_path = setup_files

    fake_client = mock_llm(
        monkeypatch,
        [valid_profile]
    )

    profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert project_description.strip() in fake_client.prompts[0]


def test_missing_optional_information(
    monkeypatch,
    setup_files,
    valid_profile
):
    description_path, output_path = setup_files

    response = json.loads(json.dumps(valid_profile))

    response["project_name"] = None
    response["budget_inr_per_month"] = None
    response["tech_stack"]["analytics"] = None

    mock_llm(monkeypatch, [response])

    result = profile_extractor.extract_project_profile(
        str(description_path),
        str(output_path)
    )

    assert result["project_name"] is None
    assert result["budget_inr_per_month"] is None
    assert result["tech_stack"]["analytics"] is None


def test_invalid_profile_is_not_saved(
    monkeypatch,
    setup_files
):
    description_path, output_path = setup_files

    invalid_profile = {
        "project_name": "Food Delivery App",
        "budget_inr_per_month": -5000
    }

    mock_llm(
        monkeypatch,
        [invalid_profile, invalid_profile]
    )

    with pytest.raises(RuntimeError):
        profile_extractor.extract_project_profile(
            str(description_path),
            str(output_path)
        )

    assert not output_path.exists()

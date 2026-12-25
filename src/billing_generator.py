
import json
from pathlib import Path
from datetime import datetime

from src.llm_client import LLMClient
from src.validators import (
    ProjectProfile,
    BillingRecordsOutput
)


def generate_billing_records(
    profile_path="data/project_profile.json",
    output_path="data/mock_billing.json"
):
    """
    Reads the project profile and generates 12-20 synthetic
    cloud billing records using Groq.

    Validates the generated records and saves them as JSON.
    """

    # Step 1: Read the project profile
    profile_file = Path(profile_path)

    if not profile_file.exists():
        raise FileNotFoundError(
            f"Project profile not found: {profile_path}"
        )

    with profile_file.open("r", encoding="utf-8") as file:
        project_profile = json.load(file)

    # Step 2: Validate the project profile
    validated_profile = ProjectProfile.model_validate(
        project_profile
    )

    project_profile = validated_profile.model_dump()

    # Step 3: Create the LLM client
    llm = LLMClient()

    billing_month = datetime.now().strftime("%Y-%m")

    # Step 4: Define the system prompt
    system_prompt = """
    You are an expert cloud cost analyst.

    Generate realistic synthetic cloud billing records
    for the supplied software project.

    Follow these rules carefully:

    1. Generate between 12 and 20 billing records.

    2. All records must belong to exactly one billing month.

    3. Include all five service categories using these exact
       values in the service field:
       - Compute
       - Database
       - Storage
       - Networking
       - Monitoring

    4. Generate realistic resources based on the project's
       technology stack and requirements.

    5. Use exactly one cloud provider for the deployment.
       Choose AWS, Azure or GCP.

    6. Use realistic cloud regions.

    7. All costs must be in Indian Rupees (INR).

    8. Usage quantities and costs must be non-negative.

    9. Make the total billing amount reasonably related
       to the project's monthly budget. It may be below
       or above the budget.

    10. RESOURCE ID UNIQUENESS IS MANDATORY:
        - Every billing record MUST have a unique resource_id.
        - Never reuse a resource_id in another record.
        - Each record represents a separate billing entry.
        - Even if two records relate to the same underlying
          cloud resource, assign different synthetic IDs.
        - Use descriptive IDs with unique suffixes.
        - Examples:
          s3-bucket-storage-001
          s3-bucket-transfer-002
          nat-gateway-hours-001
          nat-gateway-transfer-002
          ec2-instance-compute-001
          ec2-instance-compute-002
        - Before returning the JSON, verify that every
          resource_id is unique.
        - Duplicate resource IDs are strictly prohibited.

    11. Do not claim that these records are actual
        cloud provider invoices.

    12. Every record must contain all these fields:
        month, service, provider, resource_id, region,
        usage_type, usage_quantity, unit, cost_inr,
        description.

    13. Do not omit any required field.

    14. Use simple string values for service and provider.

    15. Return a JSON object containing a "records" array.

    16. Do not include Markdown or explanatory text.
    """

    # Step 5: Create the user prompt
    user_prompt = f"""
    Generate synthetic cloud billing records using
    the following project profile.

    PROJECT PROFILE:
    {json.dumps(project_profile, indent=4, ensure_ascii=False)}

    BILLING MONTH:
    {billing_month}

    MONTHLY CLOUD BUDGET:
    {project_profile.get("budget_inr_per_month")} INR

    Generate between 12 and 20 realistic records.

    Ensure that all five service categories are represented:
    Compute, Database, Storage, Networking and Monitoring.

    Use exactly one cloud provider.

    IMPORTANT:
    Every record must have a different resource_id.

    Do not reuse IDs for different billing entries, even when
    they relate to the same underlying cloud resource.

    Use unique synthetic billing entry IDs, for example:
    - s3-bucket-storage-001
    - s3-bucket-transfer-002
    - nat-gateway-hours-001
    - nat-gateway-transfer-002

    Before returning the result, check that:
    1. There are 12-20 records.
    2. All five service categories are present.
    3. Every record uses the requested billing month.
    4. All records use the same cloud provider.
    5. Every resource_id is non-empty and unique.

    Return the records using the supplied Pydantic schema.
    """

    # Step 6: Generate structured billing records
    billing_data = llm.generate_structured_response(
        schema=BillingRecordsOutput,
        system_prompt=system_prompt,
        user_prompt=user_prompt
    )

    # Step 7: Validate the generated billing records
    validated_billing = BillingRecordsOutput.model_validate(
        billing_data
    )

    billing_dict = validated_billing.model_dump()

    records = billing_dict["records"]

    # Step 8: Perform additional business validations

    # Check the number of records
    if not 12 <= len(records) <= 20:
        raise ValueError(
            f"Expected 12-20 records, got {len(records)}."
        )

    # Check that all records belong to the same billing month
    if any(
        record["month"] != billing_month
        for record in records
    ):
        raise ValueError(
            "All billing records must belong to the "
            "requested billing month."
        )

    # Check for empty resource IDs
    resource_ids = [
        record["resource_id"].strip()
        for record in records
    ]

    if any(not resource_id for resource_id in resource_ids):
        raise ValueError(
            "Resource IDs cannot be empty."
        )

    # Check for duplicate resource IDs (case-insensitive)
    normalized_ids = [
        resource_id.casefold()
        for resource_id in resource_ids
    ]

    if len(normalized_ids) != len(set(normalized_ids)):
        raise ValueError(
            "Duplicate resource IDs found."
        )

    # Check that all records use one cloud provider
    providers = {
        record["provider"].strip().lower()
        for record in records
    }

    if len(providers) != 1:
        raise ValueError(
            "All billing records must use exactly one "
            "cloud provider."
        )

    # Check that all required service categories are present
    required_categories = {
        "compute",
        "database",
        "storage",
        "networking",
        "monitoring"
    }

    actual_categories = {
        record["service"].strip().lower()
        for record in records
    }

    missing_categories = (
        required_categories - actual_categories
    )

    if missing_categories:
        raise ValueError(
            f"Missing service categories: "
            f"{sorted(missing_categories)}"
        )

    # Step 9: Calculate total synthetic billing cost
    total_cost = sum(
        record["cost_inr"]
        for record in records
    )

    # Step 10: Save the validated billing records
    output_file = Path(output_path)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            billing_dict,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nSynthetic billing generated successfully!")
    print(f"Number of records: {len(records)}")
    print(f"Cloud provider: {records[0]['provider']}")
    print(f"Billing month: {billing_month}")
    print(f"Total synthetic cost: ₹{total_cost:,.2f}")
    print(f"Saved to: {output_file}")

    return billing_dict

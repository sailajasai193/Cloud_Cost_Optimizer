
import json
from pathlib import Path
from decimal import Decimal

from src.llm_client import LLMClient
from src.validators import (
    ProjectProfile,
    RecommendationsOutput
)


def generate_recommendations(
    profile_path="data/project_profile.json",
    report_path="data/cost_optimization_report.json"
):
    """
    Generates actionable cloud cost optimization recommendations
    using Groq, validates them and updates the cost report.
    """

    # Step 1: Load project profile
    profile_file = Path(profile_path)

    if not profile_file.exists():
        raise FileNotFoundError(
            f"Project profile not found: {profile_path}"
        )

    with profile_file.open("r", encoding="utf-8") as file:
        project_profile_data = json.load(file)

    # Step 2: Validate project profile
    project_profile = ProjectProfile.model_validate(
        project_profile_data
    )

    # Step 3: Load cost analysis report
    report_file = Path(report_path)

    if not report_file.exists():
        raise FileNotFoundError(
            f"Cost optimization report not found: {report_path}"
        )

    with report_file.open("r", encoding="utf-8") as file:
        cost_report = json.load(file)

    # Validate required report information
    required_report_fields = [
        "service_wise_cost",
        "total_cloud_cost_inr",
        "monthly_budget_inr",
        "budget_status"
    ]

    for field in required_report_fields:
        if field not in cost_report:
            raise ValueError(
                f"Missing required field in cost report: {field}"
            )

    service_costs = cost_report["service_wise_cost"]

    if not service_costs:
        raise ValueError(
            "Service-wise cost information is empty."
        )

    # Step 4: Initialize LLM
    llm = LLMClient()

    # Step 5: Prepare prompts
    system_prompt = """
    You are an expert cloud cost optimization consultant.

    Analyze the project profile and cloud cost report.
    Generate practical recommendations to reduce cloud
    infrastructure costs.

    Each recommendation MUST contain exactly these fields:

    1. title: string
    2. service: string
    3. current_cost: number
    4. potential_savings: number
    5. recommendation_type: string
    6. description: string
    7. implementation_effort: string
    8. risk_level: string
    9. steps: array of strings
    10. cloud_providers: array of strings

    Rules:

    1. Generate between 6 and 10 recommendations.

    2. Use only these five service categories:
       Compute, Database, Storage, Networking and Monitoring.

    3. Use the actual service expenditure from the cost report.

    4. The current_cost field must represent the full
       current monthly expenditure of the corresponding service.

    5. Estimate realistic monthly savings in INR.

    6. Potential savings must be non-negative and cannot
       exceed the current cost of the affected service.

    7. Across all recommendations for the same service,
       combined estimated savings must not exceed that
       service's actual monthly expenditure.

    8. Do not claim that savings are guaranteed.

    9. Consider AWS, Azure, GCP, open-source and free-tier
       alternatives where appropriate.

    10. Consider the project's technology stack and
        non-functional requirements.

    11. Do not invent infrastructure details.

    12. Avoid duplicate or overlapping recommendations.

    13. Implementation effort and risk level must be
        Low, Medium or High.

    14. Include practical implementation steps.

    15. Return all ten required fields for every recommendation.

    16. Return a JSON object containing a
        "recommendations" array.

    17. Do not include Markdown or explanatory text.
    """

    user_prompt = f"""
    Generate 6 to 10 practical cloud cost optimization
    recommendations.

    PROJECT PROFILE:
    {json.dumps(
        project_profile.model_dump(),
        indent=4,
        ensure_ascii=False
    )}

    CLOUD COST REPORT:
    {json.dumps(
        cost_report,
        indent=4,
        ensure_ascii=False
    )}

    Important:

    - Use the exact service categories from the cost report.
    - Use the actual service-wise expenditure.
    - Every recommendation must contain all 10 fields.
    - Do not use alternative field names.
    - Avoid duplicate or overlapping recommendations.
    - Do not assume infrastructure that is not mentioned.
    - Return only the structured output.
    """

    # Step 6: Generate structured recommendations
    recommendations_data = llm.generate_structured_response(
        schema=RecommendationsOutput,
        system_prompt=system_prompt,
        user_prompt=user_prompt
    )

    # Step 7: Validate using Pydantic
    validated_output = RecommendationsOutput.model_validate(
        recommendations_data
    )

    recommendations = [
        recommendation.model_dump()
        for recommendation in validated_output.recommendations
    ]

    # Step 8: Validate number of recommendations
    if not 6 <= len(recommendations) <= 10:
        raise ValueError(
            f"Expected 6-10 recommendations, got {len(recommendations)}."
        )

    # Step 9: Validate service categories and savings
    required_categories = {
        "Compute",
        "Database",
        "Storage",
        "Networking",
        "Monitoring"
    }

    actual_categories = {
        service.strip().title()
        for service in service_costs
    }

    # Store normalized service expenditure
    normalized_costs = {
        service.strip().title(): Decimal(str(cost))
        for service, cost in service_costs.items()
    }

    total_savings_by_service = {}
    seen_recommendations = set()

    for recommendation in recommendations:

        service = recommendation["service"].strip().title()

        title = recommendation["title"].strip().lower()

        if not title:
            raise ValueError(
                "Recommendation title cannot be empty."
            )

        # Validate service category
        if service not in required_categories:
            raise ValueError(
                f"Invalid service category: {service}"
            )

        if service not in normalized_costs:
            raise ValueError(
                f"Service not found in cost report: {service}"
            )

        # Check for duplicate recommendations
        recommendation_key = (service, title)

        if recommendation_key in seen_recommendations:
            raise ValueError(
                f"Duplicate recommendation found: "
                f"{recommendation['title']}"
            )

        seen_recommendations.add(recommendation_key)

        # Validate current service cost
        current_cost = Decimal(
            str(recommendation["current_cost"])
        )

        actual_service_cost = normalized_costs[service]

        if current_cost != actual_service_cost:
            raise ValueError(
                f"Current cost for {service} must match "
                f"the actual service expenditure "
                f"(₹{actual_service_cost})."
            )

        # Validate potential savings
        potential_savings = Decimal(
            str(recommendation["potential_savings"])
        )

        if potential_savings < 0:
            raise ValueError(
                "Potential savings cannot be negative."
            )

        if potential_savings > actual_service_cost:
            raise ValueError(
                f"Potential savings exceed current cost "
                f"for {service}."
            )

        # Validate combined savings for each service
        total_savings_by_service[service] = (
            total_savings_by_service.get(
                service,
                Decimal("0")
            ) + potential_savings
        )

        # Validate implementation effort and risk
        
# Validate and normalize implementation effort and risk
        valid_levels = {"Low", "Medium", "High"}

        effort = recommendation["implementation_effort"].strip().title()
        risk = recommendation["risk_level"].strip().title()

        if effort not in valid_levels:
            raise ValueError(
                f"Invalid implementation effort '{effort}' for "
                f"{recommendation['title']}. Expected Low, Medium or High."
            )

        if risk not in valid_levels:
            raise ValueError(
                f"Invalid risk level '{risk}' for "
                f"{recommendation['title']}. Expected Low, Medium or High."
            )

        # Store normalized values
        recommendation["implementation_effort"] = effort
        recommendation["risk_level"] = risk


        # Validate practical implementation steps
        if not recommendation["steps"]:
            raise ValueError(
                f"Implementation steps missing for "
                f"{recommendation['title']}."
            )

        if not recommendation["cloud_providers"]:
            raise ValueError(
                f"Cloud providers missing for "
                f"{recommendation['title']}."
            )

    # Step 10: Ensure combined savings do not exceed service costs
    for service, total_savings in total_savings_by_service.items():

        if total_savings > normalized_costs[service]:
            raise ValueError(
                f"Combined recommendations for {service} "
                f"claim savings greater than its actual expenditure."
            )

    # Step 11: Calculate total estimated monthly savings
    total_estimated_savings = sum(
        (
            Decimal(str(recommendation["potential_savings"]))
            for recommendation in recommendations
        ),
        Decimal("0")
    )

    # Step 12: Add recommendations to the existing report
    updated_report = cost_report.copy()

    updated_report["recommendations"] = recommendations

    updated_report["total_estimated_monthly_savings_inr"] = float(
        total_estimated_savings
    )

    # Step 13: Save updated report
    with report_file.open("w", encoding="utf-8") as file:
        json.dump(
            updated_report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Step 14: Display results
    print("\nCloud cost recommendations generated successfully!")

    print(
        f"Number of recommendations: {len(recommendations)}"
    )

    for index, recommendation in enumerate(
        recommendations,
        start=1
    ):
        print(f"\n{index}. {recommendation['title']}")

        print(f"   Service: {recommendation['service']}")

        print(
            f"   Estimated monthly savings: "
            f"₹{recommendation['potential_savings']:,.2f}"
        )

        print(
            f"   Effort: "
            f"{recommendation['implementation_effort']}"
        )

        print(
            f"   Risk: "
            f"{recommendation['risk_level']}"
        )

    print(
        f"\nTotal estimated monthly savings: "
        f"₹{total_estimated_savings:,.2f}"
    )

    print(f"Updated report saved to: {report_file}")

    return recommendations

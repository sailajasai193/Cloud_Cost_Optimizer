
import json
from pathlib import Path
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from src.validators import (
    ProjectProfile,
    BillingRecordsOutput
)


def round_money(value):
    """Round monetary values to two decimal places."""
    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def analyze_cloud_costs(
    profile_path="data/project_profile.json",
    billing_path="data/mock_billing.json",
    output_path="data/cost_optimization_report.json"
):
    """
    Analyzes synthetic cloud billing records using Python.

    Calculates total cost, service-wise costs, budget utilization,
    budget status and the highest-cost service.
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

    # Step 3: Load billing records
    billing_file = Path(billing_path)

    if not billing_file.exists():
        raise FileNotFoundError(
            f"Billing records not found: {billing_path}"
        )

    with billing_file.open("r", encoding="utf-8") as file:
        billing_data = json.load(file)

    # Step 4: Validate billing records
    validated_billing = BillingRecordsOutput.model_validate(
        billing_data
    )

    records = validated_billing.records

    if not records:
        raise ValueError(
            "No billing records available."
        )

    # Step 5: Get monthly budget
    if project_profile.budget_inr_per_month is None:
        raise ValueError(
            "Monthly cloud budget is missing from project profile."
        )

    budget = Decimal(
        str(project_profile.budget_inr_per_month)
    )

    if budget <= 0:
        raise ValueError(
            "Monthly cloud budget must be greater than zero."
        )

    # Step 6: Check billing month and provider consistency
    billing_months = {
        record.month for record in records
    }

    if len(billing_months) != 1:
        raise ValueError(
            "Billing records contain multiple billing months."
        )

    providers = {
        record.provider.strip()
        for record in records
    }

    if len(providers) != 1:
        raise ValueError(
            "Billing records contain multiple cloud providers."
        )

    billing_month = records[0].month
    cloud_provider = records[0].provider

    # Step 7: Calculate total cloud cost
    total_cost = sum(
        (
            Decimal(str(record.cost_inr))
            for record in records
        ),
        Decimal("0")
    )

    # Step 8: Calculate cost by service category
    service_costs = defaultdict(
        lambda: Decimal("0")
    )

    for record in records:
        service = record.service.strip().title()

        service_costs[service] += Decimal(
            str(record.cost_inr)
        )

    # Step 9: Calculate budget utilization
    budget_utilization = (
        total_cost / budget
    ) * Decimal("100")

    remaining_budget = budget - total_cost
    budget_difference = total_cost - budget

    # Step 10: Identify budget status
    if total_cost > budget:
        budget_status = "Over Budget"

    elif total_cost == budget:
        budget_status = "Budget Fully Utilized"

    else:
        budget_status = "Within Budget"

    # Step 11: Identify highest-cost service
    highest_cost_service = max(
        service_costs,
        key=service_costs.get
    )

    # Step 12: Prepare report
    report = {
        "project_name": project_profile.project_name,
        "billing_month": billing_month,
        "cloud_provider": cloud_provider,

        "monthly_budget_inr": float(
            round_money(budget)
        ),

        "total_cloud_cost_inr": float(
            round_money(total_cost)
        ),

        "remaining_budget_inr": float(
            round_money(remaining_budget)
        ),

        "budget_difference_inr": float(
            round_money(budget_difference)
        ),

        "budget_utilization_percentage": float(
            round_money(budget_utilization)
        ),

        "budget_status": budget_status,

        "highest_cost_service": highest_cost_service,

        "service_wise_cost": {
            service: float(round_money(cost))
            for service, cost in service_costs.items()
        }
    }

    # Step 13: Save report
    output_file = Path(output_path)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Step 14: Display analysis results
    print("\nCloud cost analysis completed successfully!")

    print(f"Project: {report['project_name']}")
    print(f"Billing month: {billing_month}")
    print(f"Cloud provider: {cloud_provider}")

    print(
        f"Total cost: "
        f"₹{report['total_cloud_cost_inr']:,.2f}"
    )

    print(
        f"Monthly budget: "
        f"₹{report['monthly_budget_inr']:,.2f}"
    )

    print(
        f"Budget utilization: "
        f"{report['budget_utilization_percentage']:.2f}%"
    )

    print(f"Budget status: {budget_status}")

    print(
        f"Highest cost service: "
        f"{highest_cost_service}"
    )

    print("\nService-wise costs:")

    for service, cost in report["service_wise_cost"].items():
        print(f"{service}: ₹{cost:,.2f}")

    print(f"\nReport saved to: {output_file}")

    return report

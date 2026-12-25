
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AliasChoices,
    field_validator,
    model_validator
)


# ------------------------------------------------
# 1. Technology Stack Schema
# ------------------------------------------------

class TechStack(BaseModel):

    model_config = ConfigDict(extra="ignore")

    frontend: str | None = None
    backend: str | None = None
    database: str | None = None
    storage: str | None = None
    monitoring: str | None = None
    analytics: str | None = None
    hosting: str | None = None


# ------------------------------------------------
# 2. Project Profile Schema
# ------------------------------------------------

class ProjectProfile(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        populate_by_name=True
    )

    project_name: str | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "project_name",
            "projectName",
            "name"
        ),
        description="Name of the project, or null if not provided"
    )

    description: str = Field(
        description="Original project description"
    )

    budget_inr_per_month: float | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "budget_inr_per_month",
            "monthlyCloudBudget"
        ),
        ge=0,
        description="Monthly cloud budget in INR, or null"
    )

    tech_stack: TechStack = Field(
        description="Project technologies organized by category"
    )

    non_functional_requirements: list[str] = Field(
        default_factory=list,
        validation_alias=AliasChoices(
            "non_functional_requirements",
            "nonFunctionalRequirements"
        ),
        description="Project non-functional requirements"
    )

    @field_validator("budget_inr_per_month", mode="before")
    @classmethod
    def convert_budget_to_number(cls, value):

        if isinstance(value, str):

            value = (
                value.replace("INR", "")
                .replace("₹", "")
                .replace(",", "")
                .strip()
            )

            if not value:
                return None

            return float(value)

        return value


# ------------------------------------------------
# 3. Billing Record Schema
# ------------------------------------------------

class BillingRecord(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        populate_by_name=True
    )

    month: str = Field(
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="Billing month in YYYY-MM format"
    )

    service: str = Field(
        description="Cloud service category or service name"
    )

    provider: str = Field(
        description="Cloud provider such as AWS, Azure or GCP"
    )

    resource_id: str = Field(
        min_length=1,
        description="Unique identifier of the cloud resource"
    )

    region: str = Field(
        description="Cloud region where the resource is deployed"
    )

    usage_type: str = Field(
        description="Type of resource usage"
    )

    usage_quantity: float = Field(
        ge=0,
        description="Quantity of resource usage"
    )

    unit: str = Field(
        description="Unit of measurement such as hours or GB"
    )

    cost_inr: float = Field(
        ge=0,
        description="Cost of the resource in Indian Rupees"
    )

    description: str = Field(
        validation_alias=AliasChoices(
            "description",
            "desc"
        ),
        description="Explanation of the billing record"
    )


# ------------------------------------------------
# 4. Billing Records Output Schema
# ------------------------------------------------

class BillingRecordsOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    records: list[BillingRecord] = Field(
        min_length=12,
        max_length=20,
        description="12 to 20 synthetic cloud billing records"
    )

    @model_validator(mode="after")
    def validate_unique_resource_ids(self):

        resource_ids = [
            record.resource_id for record in self.records
        ]

        if len(resource_ids) != len(set(resource_ids)):
            raise ValueError(
                "Billing records must have unique resource IDs."
            )

        return self


# ------------------------------------------------
# 5. Recommendation Schema
# ------------------------------------------------

class Recommendation(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        min_length=1,
        description="Title of the cost optimization recommendation"
    )

    service: str = Field(
        description="Cloud service affected by this recommendation"
    )

    current_cost: float = Field(
        ge=0,
        description="Current monthly cost of the affected service in INR"
    )

    potential_savings: float = Field(
        ge=0,
        description="Estimated monthly savings in INR"
    )

    recommendation_type: Literal[
        "right_sizing",
        "free_tier",
        "alternative_provider",
        "open_source",
        "optimization",
        "reserved_capacity",
        "storage_optimization",
        "networking_optimization"
    ] = Field(
        description="Supported type of optimization"
    )

    description: str = Field(
        description="Explanation of the proposed optimization"
    )

    implementation_effort: Literal[
        "low",
        "medium",
        "high"
    ] = Field(
        description="Estimated implementation effort"
    )

    risk_level: Literal[
        "low",
        "medium",
        "high"
    ] = Field(
        description="Implementation risk"
    )

    steps: list[str] = Field(
        min_length=1,
        description="Actionable implementation steps"
    )

    cloud_providers: list[str] = Field(
        min_length=1,
        description="Applicable cloud providers"
    )

    @field_validator(
        "implementation_effort",
        "risk_level",
        mode="before"
    )
    @classmethod
    def normalize_effort_and_risk(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value

    @model_validator(mode="after")
    def validate_savings(self):

        if self.potential_savings > self.current_cost:
            raise ValueError(
                "Potential savings cannot exceed the "
                "current cost of the affected service."
            )

        return self


# ------------------------------------------------
# 6. Recommendations Output Schema
# ------------------------------------------------

class RecommendationsOutput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    recommendations: list[Recommendation] = Field(
        min_length=6,
        max_length=10,
        description="6 to 10 actionable cost optimization recommendations"
    )


# ------------------------------------------------
# 7. Cost Analysis Schema
# ------------------------------------------------

class CostAnalysis(BaseModel):

    model_config = ConfigDict(extra="forbid")

    total_monthly_cost: float = Field(ge=0)

    budget: float | None = Field(
        default=None,
        ge=0
    )

    budget_variance: float | None = None

    budget_utilization_percentage: float | None = Field(
        default=None,
        ge=0
    )

    service_costs: dict[str, float]

    provider_costs: dict[str, float]

    high_cost_services: dict[str, float]

    is_over_budget: bool


# ------------------------------------------------
# 8. Cost Optimization Report Schema
# ------------------------------------------------

class ReportSummary(BaseModel):

    model_config = ConfigDict(extra="forbid")

    total_potential_savings: float = Field(ge=0)

    savings_percentage: float = Field(ge=0)

    recommendations_count: int = Field(ge=0)

    high_impact_recommendations: int = Field(ge=0)


class CostOptimizationReport(BaseModel):

    model_config = ConfigDict(extra="forbid")

    project_name: str | None = None

    analysis: CostAnalysis

    recommendations: list[Recommendation]

    summary: ReportSummary


# ------------------------------------------------
# 9. Validation Functions
# ------------------------------------------------

def validate_project_profile(data: dict):
    return ProjectProfile.model_validate(data)


def validate_billing_records(data: dict):
    return BillingRecordsOutput.model_validate(data)


def validate_recommendations(data: dict):
    return RecommendationsOutput.model_validate(data)


def validate_cost_analysis(data: dict):
    return CostAnalysis.model_validate(data)


def validate_cost_optimization_report(data: dict):
    return CostOptimizationReport.model_validate(data)

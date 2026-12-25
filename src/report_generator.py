
import json
from pathlib import Path
from html import escape


def generate_html_report(
    report_path="data/cost_optimization_report.json",
    output_path="data/cost_optimization_report.html"
):
    """
    Generates a professional HTML cloud cost optimization
    report using the analyzed billing data and recommendations.
    """

    # Step 1: Load the cost optimization report
    report_file = Path(report_path)

    if not report_file.exists():
        raise FileNotFoundError(
            f"Cost optimization report not found: {report_path}"
        )

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    # Step 2: Extract report information
    project_name = escape(
        str(report.get("project_name") or "Unnamed Project")
    )

    billing_month = escape(
        str(report.get("billing_month", "N/A"))
    )

    cloud_provider = escape(
        str(report.get("cloud_provider", "N/A"))
    )

    monthly_budget = float(
        report.get("monthly_budget_inr", 0)
    )

    total_cost = float(
        report.get("total_cloud_cost_inr", 0)
    )

    remaining_budget = float(
        report.get("remaining_budget_inr", 0)
    )

    budget_utilization = float(
        report.get("budget_utilization_percentage", 0)
    )

    budget_status = escape(
        str(report.get("budget_status", "N/A"))
    )

    highest_cost_service = escape(
        str(report.get("highest_cost_service", "N/A"))
    )

    service_costs = report.get("service_wise_cost", {})

    recommendations = report.get("recommendations", [])

    total_savings = float(
        report.get("total_estimated_monthly_savings_inr", 0)
    )

    # Step 3: Generate service-wise cost rows
    service_rows = ""

    for service, cost in service_costs.items():

        cost = float(cost)

        percentage = (
            (cost / total_cost) * 100
            if total_cost > 0
            else 0
        )

        service_rows += f"""
        <tr>
            <td>{escape(str(service))}</td>
            <td>₹{cost:,.2f}</td>
            <td>{percentage:.2f}%</td>
        </tr>
        """

    # Step 4: Generate recommendation cards
    recommendation_cards = ""

    for index, recommendation in enumerate(
        recommendations,
        start=1
    ):

        title = escape(
            str(recommendation.get("title", "N/A"))
        )

        service = escape(
            str(recommendation.get("service", "N/A"))
        )

        description = escape(
            str(recommendation.get("description", ""))
        )

        recommendation_type = escape(
            str(recommendation.get("recommendation_type", "N/A"))
        )

        effort = recommendation.get(
            "implementation_effort",
            recommendation.get("effort", "N/A")
        )

        risk = recommendation.get(
            "risk_level",
            recommendation.get("risk", "N/A")
        )

        savings = float(
            recommendation.get("potential_savings", 0)
        )

        steps = recommendation.get("steps", [])

        providers = recommendation.get("cloud_providers", [])

        steps_html = "".join(
            f"<li>{escape(str(step))}</li>"
            for step in steps
        )

        providers_html = ", ".join(
            escape(str(provider))
            for provider in providers
        )

        recommendation_cards += f"""
        <div class="recommendation-card">

            <h3>{index}. {title}</h3>

            <p>{description}</p>

            <div class="recommendation-details">

                <span>
                    <strong>Service:</strong> {service}
                </span>

                <span>
                    <strong>Type:</strong> {recommendation_type}
                </span>

                <span>
                    <strong>Monthly Savings:</strong>
                    ₹{savings:,.2f}
                </span>

                <span>
                    <strong>Effort:</strong> {effort}
                </span>

                <span>
                    <strong>Risk:</strong> {risk}
                </span>

                <span>
                    <strong>Providers:</strong> {providers_html}
                </span>

            </div>

            <h4>Implementation Steps</h4>

            <ol>
                {steps_html}
            </ol>

        </div>
        """

    if not recommendation_cards:
        recommendation_cards = """
        <p>No recommendations are available yet.
        Generate recommendations to include them in this report.</p>
        """

    # Step 5: Determine budget status styling
    status_class = (
        "over-budget"
        if "over" in budget_status.lower()
        else "within-budget"
        if "within" in budget_status.lower()
        else "fully-utilized"
    )

    # Step 6: Build HTML report
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">

    <head>

        <meta charset="UTF-8">

        <meta name="viewport"
              content="width=device-width, initial-scale=1.0">

        <title>Cloud Cost Optimization Report</title>

        <style>

            * {{
                box-sizing: border-box;
            }}

            body {{
                font-family: Arial, sans-serif;
                background: #f4f6fb;
                color: #263238;
                margin: 0;
                padding: 30px;
                line-height: 1.6;
            }}

            .container {{
                max-width: 1100px;
                margin: auto;
            }}

            .header {{
                background: #243b75;
                color: white;
                padding: 35px;
                border-radius: 12px;
                margin-bottom: 25px;
            }}

            .header h1 {{
                margin: 0;
                font-size: 30px;
            }}

            .header p {{
                margin-bottom: 0;
                color: #dce5ff;
            }}

            .section {{
                background: white;
                padding: 25px;
                border-radius: 12px;
                margin-bottom: 25px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            }}

            .section h2 {{
                color: #243b75;
                margin-top: 0;
                border-bottom: 2px solid #edf0f7;
                padding-bottom: 10px;
            }}

            .summary-grid {{
                display: grid;
                grid-template-columns:
                    repeat(auto-fit, minmax(200px, 1fr));
                gap: 18px;
            }}

            .summary-card {{
                background: #f4f6fb;
                padding: 20px;
                border-radius: 10px;
                border-left: 4px solid #4263a5;
            }}

            .summary-card p {{
                margin: 0;
                color: #667085;
                font-size: 14px;
            }}

            .summary-card h3 {{
                margin: 8px 0 0;
                font-size: 23px;
                color: #243b75;
            }}

            .status {{
                display: inline-block;
                padding: 7px 14px;
                border-radius: 20px;
                font-weight: bold;
            }}

            .within-budget {{
                background: #d9f5e4;
                color: #13733b;
            }}

            .over-budget {{
                background: #ffe1e1;
                color: #b42318;
            }}

            .fully-utilized {{
                background: #fff0cc;
                color: #8a5700;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 15px;
            }}

            th, td {{
                padding: 13px;
                text-align: left;
                border-bottom: 1px solid #e8ebf2;
            }}

            th {{
                background: #edf1fa;
                color: #243b75;
            }}

            .recommendation-card {{
                border: 1px solid #e1e5ee;
                border-radius: 10px;
                padding: 20px;
                margin-bottom: 18px;
                background: #fcfcff;
            }}

            .recommendation-card h3 {{
                color: #243b75;
                margin-top: 0;
            }}

            .recommendation-details {{
                display: grid;
                grid-template-columns:
                    repeat(auto-fit, minmax(220px, 1fr));
                gap: 10px;
                background: #f4f6fb;
                padding: 15px;
                border-radius: 8px;
                margin: 15px 0;
            }}

            .recommendation-card h4 {{
                color: #243b75;
            }}

            .recommendation-card li {{
                margin-bottom: 6px;
            }}

            .footer {{
                text-align: center;
                color: #777;
                padding: 20px;
                font-size: 13px;
            }}

            @media print {{
                body {{
                    background: white;
                    padding: 0;
                }}

                .section, .header {{
                    box-shadow: none;
                    break-inside: avoid;
                }}

                .recommendation-card {{
                    break-inside: avoid;
                }}
            }}

        </style>

    </head>

    <body>

    <div class="container">

        <div class="header">

            <h1>Cloud Cost Optimization Report</h1>

            <p>Project: {project_name}</p>

            <p>Billing Month: {billing_month}</p>

            <p>Cloud Provider: {cloud_provider}</p>

        </div>

        <div class="section">

            <h2>Executive Summary</h2>

            <div class="summary-grid">

                <div class="summary-card">
                    <p>Total Cloud Cost</p>
                    <h3>₹{total_cost:,.2f}</h3>
                </div>

                <div class="summary-card">
                    <p>Monthly Budget</p>
                    <h3>₹{monthly_budget:,.2f}</h3>
                </div>

                <div class="summary-card">
                    <p>Remaining Budget</p>
                    <h3>₹{remaining_budget:,.2f}</h3>
                </div>

                <div class="summary-card">
                    <p>Budget Utilization</p>
                    <h3>{budget_utilization:.2f}%</h3>
                </div>

                <div class="summary-card">
                    <p>Estimated Monthly Savings</p>
                    <h3>₹{total_savings:,.2f}</h3>
                </div>

            </div>

            <p>
                <strong>Budget Status:</strong>
                <span class="status {status_class}">
                    {budget_status}
                </span>
            </p>

            <p>
                <strong>Highest Cost Service:</strong>
                {highest_cost_service}
            </p>

        </div>

        <div class="section">

            <h2>Service-wise Cost Breakdown</h2>

            <table>

                <thead>
                    <tr>
                        <th>Service</th>
                        <th>Monthly Cost</th>
                        <th>Percentage of Total Cost</th>
                    </tr>
                </thead>

                <tbody>
                    {service_rows}
                </tbody>

            </table>

        </div>

        <div class="section">

            <h2>Cost Optimization Recommendations</h2>

            {recommendation_cards}

        </div>

        <div class="footer">

            <p>
                Generated by AI-Powered Cloud Cost Optimizer.
            </p>

            <p>
                Billing data is synthetic and intended for
                demonstration and analysis purposes.
            </p>

        </div>

    </div>

    </body>
    </html>
    """

    # Step 7: Save HTML report
    output_file = Path(output_path)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file.write_text(
        html_content,
        encoding="utf-8"
    )

    print("\nHTML report generated successfully!")
    print(f"Report saved to: {output_file}")

    return str(output_file)

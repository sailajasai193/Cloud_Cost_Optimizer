
import json
from pathlib import Path

from src.profile_extractor import extract_project_profile
from src.billing_generator import generate_billing_records
from src.cost_analyzer import analyze_cloud_costs
from src.recommendation_engine import generate_recommendations
from src.report_generator import generate_html_report


DESCRIPTION_PATH = "data/project_description.txt"
REPORT_PATH = "data/cost_optimization_report.json"


def enter_project_description():
    """Accept a new project description from the user."""

    print("\n--- Enter Project Description ---")

    print("Enter your project description.")
    print("Type 'END' on a new line when finished.\n")

    lines = []

    while True:
        line = input()

        if line.strip().upper() == "END":
            break

        lines.append(line)

    description = "\n".join(lines).strip()

    if not description:
        print("Project description cannot be empty.")
        return

    description_file = Path(DESCRIPTION_PATH)
    description_file.parent.mkdir(parents=True, exist_ok=True)

    description_file.write_text(description, encoding="utf-8")

    print("\nProject description saved successfully!")


def run_complete_analysis():
    """Run the complete cloud cost optimization workflow."""

    try:
        print("\n======================================")
        print("       RUNNING COMPLETE ANALYSIS")
        print("======================================")

        # Step 1: Extract project profile
        print("\nStep 1: Extracting project profile...")

        extract_project_profile()

        # Step 2: Generate synthetic billing
        print("\nStep 2: Generating synthetic billing...")

        generate_billing_records()

        # Step 3: Analyze cloud costs
        print("\nStep 3: Analyzing cloud costs...")

        analyze_cloud_costs()

        # Step 4: Generate recommendations
        print("\nStep 4: Generating optimization recommendations...")

        generate_recommendations()

        print("\n======================================")
        print(" COMPLETE ANALYSIS FINISHED SUCCESSFULLY")
        print("======================================")

        print(f"\nFinal report: {REPORT_PATH}")

    except Exception as error:
        print(f"\nAnalysis failed: {error}")


def view_recommendations():
    """Display recommendations from the saved report."""

    report_file = Path(REPORT_PATH)

    if not report_file.exists():
        print("\nNo cost report found.")
        print("Please run the complete analysis first.")
        return

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    recommendations = report.get("recommendations", [])

    if not recommendations:
        print("\nNo recommendations available.")
        print("Please run the complete analysis first.")
        return

    print("\n======================================")
    print("       COST OPTIMIZATION TIPS")
    print("======================================")

    for index, item in enumerate(recommendations, start=1):

        print(f"\n{index}. {item['title']}")
        print(f"   Service: {item['service']}")
        print(f"   Current Cost: ₹{item['current_cost']:,.2f}")

        print(
            f"   Potential Monthly Savings: "
            f"₹{item['potential_savings']:,.2f}"
        )

        print(f"   Type: {item['recommendation_type']}")
        print(f"   Description: {item['description']}")
        print(f"   Effort: {item['implementation_effort']}")
        print(f"   Risk: {item['risk_level']}")

        print("   Implementation Steps:")

        for step_number, step in enumerate(item["steps"], start=1):
            print(f"      {step_number}. {step}")

        print(
            f"   Alternatives: "
            f"{', '.join(item['cloud_providers'])}"
        )



import html
import json
from pathlib import Path


def export_report():
    report_file = Path(REPORT_PATH)

    if not report_file.exists():
        print("\nNo report available to export.")
        print("Please run the complete analysis first.")
        return

    try:
        with report_file.open("r", encoding="utf-8") as file:
            report = json.load(file)

        destination = input(
            "\nEnter HTML filename (default: cloud_cost_report.html): "
        ).strip()

        if not destination:
            destination = "cloud_cost_report.html"

        destination_path = Path(destination)

        if destination_path.suffix.lower() != ".html":
            destination_path = destination_path.with_suffix(".html")

        esc = lambda value: html.escape(str(value))

        service_rows = ""
        for service, cost in report.get("service_wise_cost", {}).items():
            service_rows += f"""
            <tr>
                <td>{esc(service)}</td>
                <td>₹{cost:,.2f}</td>
            </tr>
            """

        recommendation_rows = ""
        for index, item in enumerate(
            report.get("recommendations", []), start=1
        ):
            steps = "".join(
                f"<li>{esc(step)}</li>"
                for step in item.get("steps", [])
            )

            providers = ", ".join(item.get("cloud_providers", []))

            recommendation_rows += f"""
            <tr>
                <td>{index}</td>
                <td>
                    <strong>{esc(item['title'])}</strong><br>
                    {esc(item['description'])}
                    <ul>{steps}</ul>
                </td>
                <td>{esc(item['service'])}</td>
                <td>₹{item['potential_savings']:,.2f}</td>
                <td>{esc(item['implementation_effort'])}</td>
                <td>{esc(item['risk_level'])}</td>
                <td>{esc(providers)}</td>
            </tr>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Cloud Cost Optimization Report</title>

            <style>
                body {{
                    font-family: Arial, sans-serif;
                    background: #f4f6fb;
                    margin: 0;
                    padding: 30px;
                    color: #263238;
                }}

                .container {{
                    max-width: 1100px;
                    margin: auto;
                    background: white;
                    padding: 30px;
                    border-radius: 12px;
                }}

                h1, h2 {{
                    color: #243b70;
                }}

                .summary {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 15px;
                }}

                .card {{
                    background: #eef3ff;
                    padding: 20px;
                    border-radius: 8px;
                }}

                .card h3 {{
                    margin-top: 0;
                    font-size: 14px;
                }}

                .card p {{
                    font-size: 22px;
                    font-weight: bold;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }}

                th, td {{
                    padding: 12px;
                    border: 1px solid #ddd;
                    text-align: left;
                    vertical-align: top;
                }}

                th {{
                    background: #243b70;
                    color: white;
                }}

                tr:nth-child(even) {{
                    background: #f7f8fc;
                }}

                .status {{
                    font-weight: bold;
                    color: #167544;
                }}

                @media print {{
                    body {{ background: white; padding: 0; }}
                    .container {{ box-shadow: none; }}
                }}
            </style>
        </head>

        <body>
            <div class="container">

                <h1>AI-Powered Cloud Cost Optimization Report</h1>

                <p><strong>Project:</strong> {esc(report['project_name'])}</p>
                <p><strong>Billing Month:</strong> {esc(report['billing_month'])}</p>
                <p><strong>Cloud Provider:</strong> {esc(report['cloud_provider'])}</p>

                <h2>Cost Summary</h2>

                <div class="summary">
                    <div class="card">
                        <h3>Monthly Budget</h3>
                        <p>₹{report['monthly_budget_inr']:,.2f}</p>
                    </div>

                    <div class="card">
                        <h3>Total Cloud Cost</h3>
                        <p>₹{report['total_cloud_cost_inr']:,.2f}</p>
                    </div>

                    <div class="card">
                        <h3>Budget Utilization</h3>
                        <p>{report['budget_utilization_percentage']:.2f}%</p>
                    </div>

                    <div class="card">
                        <h3>Budget Status</h3>
                        <p class="status">{esc(report['budget_status'])}</p>
                    </div>
                </div>

                <h2>Service-wise Cost Breakdown</h2>

                <table>
                    <tr>
                        <th>Service</th>
                        <th>Cost</th>
                    </tr>
                    {service_rows}
                </table>

                <p>
                    <strong>Highest Cost Service:</strong>
                    {esc(report['highest_cost_service'])}
                </p>

                <h2>Optimization Recommendations</h2>

                <table>
                    <tr>
                        <th>#</th>
                        <th>Recommendation</th>
                        <th>Service</th>
                        <th>Potential Savings</th>
                        <th>Effort</th>
                        <th>Risk</th>
                        <th>Providers</th>
                    </tr>
                    {recommendation_rows}
                </table>

                <p style="margin-top: 30px; color: gray;">
                    Generated by AI-Powered Cloud Cost Optimizer.
                    Cost and savings figures are estimates, not guaranteed.
                </p>

            </div>
        </body>
        </html>
        """

        destination_path.parent.mkdir(parents=True, exist_ok=True)
        destination_path.write_text(
            html_content, encoding="utf-8"
        )

        print("\nHTML report exported successfully!")
        print(f"Export location: {destination_path.resolve()}")

    except Exception as error:
        print(f"\nExport failed: {error}")




def main():

    while True:

        print("\n")
        print("=" * 48)
        print("       AI-POWERED CLOUD COST OPTIMIZER")
        print("=" * 48)

        print("\n1. Enter New Project Description")
        print("2. Run Complete Cost Analysis")
        print("3. View Optimization Recommendations")
        print("4. Export HTML Report")
        print("5. Exit")

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == "1":
            enter_project_description()

        elif choice == "2":
            run_complete_analysis()

        elif choice == "3":
            view_recommendations()

        elif choice == "4":
            generate_html_report()

        elif choice == "5":
            print("\nThank you for using Cloud Cost Optimizer!")
            break

        else:
            print("\nInvalid choice. Please enter a number between 1 and 5.")






if __name__ == "__main__":
    main()

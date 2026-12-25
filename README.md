# AI-Powered Cloud Cost Optimizer

An LLM-driven, budget-aware cloud cost optimization system that analyzes project requirements, generates synthetic cloud billing data, identifies budget utilization, and provides intelligent cost optimization recommendations.

---

## Key Features

- **LLM-Based Project Profile Extraction:** Extracts structured project information from a project description, including project name, monthly budget, technology stack, and non-functional requirements.
- **Synthetic Cloud Billing Generation:** Generates simulated AWS billing records based on the extracted project profile.
- **Budget Analysis:** Calculates total cloud expenditure, budget utilization, remaining budget, and spending distribution across services.
- **Cost Optimization Recommendations:** Generates actionable recommendations to reduce cloud expenses while considering budget and project requirements.
- **Service-Wise Cost Breakdown:** Analyzes expenses across Compute, Database, Storage, Networking, and Monitoring.
- **Structured Data Validation:** Uses Pydantic models to validate generated project profiles, billing records, and recommendations.
- **Report Generation:** Generates a structured cost optimization report in JSON format.
- **Menu-Driven CLI:** Allows users to execute different stages of the workflow independently or run the complete analysis.
- **Automated Testing:** Uses Pytest to validate application functionality and individual modules.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| LangChain | LLM integration |
| Groq API | LLM inference |
| Llama | Language model |
| Pydantic | Data validation and structured schemas |
| JSON | Structured input and output |
| Pytest | Automated testing |
| AWS (Simulated) | Cloud billing and service cost modeling |

## Project Workflow

1. **Input Project Description:** The user provides project requirements through a text file.
2. **Profile Extraction:** The LLM extracts project details and generates a structured project profile.
3. **Billing Generation:** Synthetic AWS billing records are generated according to the project profile and monthly budget.
4. **Cost Analysis:** The application calculates total expenditure, budget utilization, remaining budget, and service-wise costs.
5. **Recommendation Generation:** The LLM generates cost optimization recommendations based on the billing analysis.
6. **Report Generation:** The final cost analysis and recommendations are compiled into a structured JSON report.

## Project Structure

```text
OPENTEXT_PROJECT/
│
├── data/
│   ├── project_description.txt
│   └── cost_optimization_report.json
│
├── src/
│   ├── llm_client.py
│   ├── profile_extractor.py
│   ├── billing_generator.py
│   ├── cost_analyzer.py
│   ├── recommendation_engine.py
│   ├── validators.py
│   └── report_generator.py
│
├── tests/
│   ├── test_pipeline.py
│   ├── test_profile_extractor.py
│   ├── test_billing_generator.py
│   ├── test_cost_analyzer.py
│   └── test_recommendation_engine.py
│
├── cost_optimizer.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```


## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sailajasai193/Cloud_Cost_Optimizer.git
```

### 2. Navigate to the Project Directory

```bash
cd Cloud_Cost_Optimizer
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Get an API key from [Groq Console](https://console.groq.com/).



## Usage

### Run the Application

```bash
python cost_optimizer.py
```

The application provides the following menu:

```text
===============================================
       AI-POWERED CLOUD COST OPTIMIZER
===============================================

1. Enter New Project Description
2. Run Complete Cost Analysis
3. View Optimization Recommendations
4. Exit

===============================================
```

Select the required option to execute the corresponding functionality.

### Input

Provide a project description containing information such as:

- Project name and description
- Monthly cloud budget
- Technology stack
- Non-functional requirements

### Output

The application generates:

- Structured project profile
- Synthetic cloud billing records
- Budget utilization analysis
- Service-wise expenditure breakdown
- Cost optimization recommendations
- Final JSON cost optimization report

## Running Tests

Run all automated tests:

```bash
python -m pytest -v
```

Run an individual test module:

```bash
python -m pytest tests/test_pipeline.py -v
```

---


## AI Usage & Academic Integrity

**ChatGPT (OpenAI):** Used as an AI coding assistant to review the project against assignment requirements, assist with documentation, and suggest code improvements and fixes.

- Helped refine LLM prompts and structured output generation.
- Helped identify potential issues and improve code quality through iterative reviews.

All final implementation and integration decisions were made by the author.

## Author

**Nilla Sailaja Sai**





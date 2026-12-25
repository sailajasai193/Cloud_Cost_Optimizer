
import json
from pathlib import Path

from src.llm_client import LLMClient
from src.validators import ProjectProfile


def extract_project_profile(
    description_path="data/project_description.txt",
    output_path="data/project_profile.json"
):
    """
    Reads a project description, extracts structured information
    using Groq, validates it using Pydantic and saves it as JSON.

    If extraction or validation fails, retries once with a
    stricter prompt.
    """

    # Step 1: Read the project description
    description_file = Path(description_path)

    if not description_file.exists():
        raise FileNotFoundError(
            f"Project description not found: {description_path}"
        )

    project_description = description_file.read_text(
        encoding="utf-8"
    ).strip()

    if not project_description:
        raise ValueError(
            "Project description cannot be empty."
        )

    # Step 2: Create the LLM client
    llm = LLMClient()

    # Step 3: Define the system prompt
    system_prompt = """
    You are an expert cloud infrastructure analyst.

    Extract structured project information exclusively
    from the supplied project description.

    Rules:

    1. Extract only information explicitly supported
       by the given description.

    2. Never invent technologies, project details,
       budget values or requirements.

    3. Extract the project name from the description.

    If an explicit project name is provided, use it.

    If no explicit name is provided but the application
    type is clearly identifiable, generate a short,
    descriptive project name based on that type.

    Example:
    "We are building a food delivery app"
    → "Food Delivery App"

    Return null only if the project purpose cannot
    be identified.

    4. If the monthly cloud budget is not mentioned,
       return null.

    5. Extract the following technology fields:
       frontend, backend, database, storage,
       monitoring, analytics and hosting.

    6. Return null for every missing technology field.

    7. Extract non-functional requirements only when
       supported by the original description.

    8. Do not add assumptions or recommendations.

    9. Generate a concise project description that
       accurately represents the supplied information.
    

    10. Return output matching the supplied schema exactly.

    11. Do not include Markdown or explanations.
    12. Preserve the original project description exactly as supplied.
      Do not summarize, shorten or rewrite it.
    """

    user_prompt = f"""
    Extract the project profile from the description below.

    <PROJECT_DESCRIPTION>
    {project_description}
    </PROJECT_DESCRIPTION>
    """

    # Step 4: Extract and validate the profile
    profile_data = None
    last_error = None

    for attempt in range(2):

        try:
            current_system_prompt = system_prompt

            # Use a stricter prompt on the second attempt
            if attempt == 1:
                current_system_prompt += """

                IMPORTANT: Your previous response could not be
                validated.

                Return a valid structured response that follows
                every field and type in the supplied schema.

                Use null for missing optional information.
                Do not invent or assume any values.
                Return only the structured output.
                """

            # Get structured output from Groq
            profile = llm.generate_structured_response(
                schema=ProjectProfile,
                system_prompt=current_system_prompt,
                user_prompt=user_prompt
            )

            # Handle both Pydantic objects and dictionaries
            if isinstance(profile, ProjectProfile):
                validated_profile = profile
            else:
                validated_profile = ProjectProfile.model_validate(
                    profile
                )

            # Convert the validated Pydantic object to a dictionary
            profile_data = validated_profile.model_dump()

            # Extraction and validation succeeded
            break

        except Exception as error:
            last_error = error

            print(
                f"Profile extraction/validation failed "
                f"(attempt {attempt + 1}/2): {error}"
            )

            if attempt == 1:
                raise RuntimeError(
                    "Unable to extract a valid project profile "
                    "after two attempts."
                ) from last_error

    # Step 5: Save the validated profile as JSON
    output_file = Path(output_path)
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            profile_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nProject profile extracted successfully!")
    print(f"Saved to: {output_file}")

    return profile_data

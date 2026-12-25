
import os
import time

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


class LLMClient:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")
        model_name = os.getenv("GROQ_MODEL")   ##"openai/gpt-oss-20b"

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing in .env")

        if not model_name:
            raise ValueError("GROQ_MODEL is missing in .env")

        self.llm = ChatGroq(
            model=model_name,
            groq_api_key=api_key,
            temperature=0,
            max_retries=2,
            timeout=60
        )

    def generate_response(
        self,
        system_prompt,
        user_prompt,
        max_tokens=2000
    ):

        messages = [
            ("system", system_prompt),
            ("human", user_prompt)
        ]

        for attempt in range(3):

            try:
                response = self.llm.invoke(
                    messages,
                    max_tokens=max_tokens
                )

                return response.content

            except Exception as error:

                print(f"LLM request failed: {error}")

                if attempt == 2:
                    raise RuntimeError(
                        "Unable to get response from Groq."
                    ) from error

                time.sleep(2 ** attempt)

    
    def generate_structured_response(
        self,
        schema,
        system_prompt,
        user_prompt
    ):

        structured_llm = self.llm.with_structured_output(
            schema,
            method="json_schema"
        )

        messages = [
            (
                "system",
                system_prompt
                + "\nReturn ONLY a valid JSON object. "
                + "Do not include Markdown or explanations. "
                + "Follow the supplied schema exactly."
            ),
            ("human", user_prompt)
        ]

        for attempt in range(3):

            try:
                return structured_llm.invoke(
                    messages,
                    max_tokens=6000
                )

            except Exception as error:

                print(
                    f"Structured output failed "
                    f"(attempt {attempt + 1}/3): {error}"
                )

                if attempt == 2:
                    raise RuntimeError(
                        "Unable to generate structured output."
                    ) from error

                time.sleep(2 ** attempt)

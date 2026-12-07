
import json
import re

from langchain_google_genai import ChatGoogleGenerativeAI
from models.schemas import InterviewerFeedback


# --------------------------------------------------
# 1. INITIALIZE GEMINI MODEL
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


# --------------------------------------------------
# 2. EXTRACT JSON FROM GEMINI RESPONSE
# --------------------------------------------------

def extract_json(content):

    # Handle empty response
    if not content:
        raise ValueError(
            "Gemini returned an empty response. "
            "Please check the model response."
        )

    # Handle list-based responses
    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, dict):
                text_parts.append(item.get("text", ""))
            else:
                text_parts.append(str(item))

        content = "".join(text_parts)

    content = str(content).strip()

    if not content:
        raise ValueError("Gemini returned empty text.")

    # Remove Markdown JSON code fences
    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(r"\s*```$", "", content)

    # Extract JSON object
    start = content.find("{")
    end = content.rfind("}")

    if start == -1 or end == -1:
        raise ValueError(
            f"No valid JSON object found in Gemini response: {content}"
        )

    json_text = content[start:end + 1]

    # Remove accidental bullet characters before JSON properties
    json_text = re.sub(
        r'(?m)^([ \t]*)[-*][ \t]+(?="[^"]+"\s*:)',
        r'\1',
        json_text
    )

    try:
        return json.loads(json_text)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {json_text}"
        ) from error


# --------------------------------------------------
# 3. PARSE INTERVIEWER FEEDBACK
# --------------------------------------------------

def parse_feedback(feedback: InterviewerFeedback):

    prompt = f"""
    You are an expert technical interview feedback parser.

    Analyze the following interviewer feedback.

    Interviewer ID: {feedback.interviewer_id}

    Interview Round: {feedback.interview_round}

    Feedback: {feedback.feedback}

    Ratings: {feedback.ratings}

    Extract the following information:

    1. Positive observations
    2. Negative observations
    3. Technical strengths
    4. Technical weaknesses
    5. Evidence from the feedback
    6. Unsupported opinions
    7. Relevant competencies

    The five competencies are:

    - Code Quality
    - Problem Solving
    - Communication
    - Ownership
    - Scalability

    Important rules:

    - Never invent evidence.
    - Do not assume missing information.
    - Separate observed facts from opinions.
    - Identify unsupported statements.
    - Do not treat missing evidence as negative performance.
    - Return exactly one valid JSON object.
    - Do not use Markdown code fences.
    - Do not include explanations outside the JSON.
    - Do not use bullet points before JSON property names.
    - Ensure all property names and string values use double quotes.
    - Ensure the JSON contains no trailing commas.

    Required JSON structure:

    {{
        "interviewer_id": "{feedback.interviewer_id}",
        "interview_round": "{feedback.interview_round}",
        "positive_observations": [],
        "negative_observations": [],
        "technical_strengths": [],
        "technical_weaknesses": [],
        "evidence": [],
        "unsupported_opinions": [],
        "competencies": []
    }}
    """

    response = llm.invoke(prompt)

    content = response.content

    result = extract_json(content)

    required_keys = [
        "interviewer_id",
        "interview_round",
        "positive_observations",
        "negative_observations",
        "technical_strengths",
        "technical_weaknesses",
        "evidence",
        "unsupported_opinions",
        "competencies"
    ]

    for key in required_keys:

        if key not in result:
            raise ValueError(
                f"Missing required field in parser response: {key}"
            )

    return result

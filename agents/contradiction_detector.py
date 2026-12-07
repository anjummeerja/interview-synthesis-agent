import json

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from models.schemas import Contradiction

load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)


def detect_contradictions(parsed_feedback):

    prompt = f"""
    You are an objective interview feedback auditor.

    Analyze feedback from multiple interviewers.

    Interview Feedback:
    {json.dumps(parsed_feedback, indent=2)}

    Identify the following:

    1. CONTRADICTIONS:
       Find cases where interviewers provide conflicting
       observations about the same competency.

    2. UNSUPPORTED OPINIONS:
       Identify statements that make judgments without
       providing specific supporting evidence.

    RULES:

    - Compare feedback across interviewers.
    - Consider the interview round and context.
    - Do not treat missing information as negative feedback.
    - Do not assume that different observations are contradictions.
    - Do not invent evidence.
    - Do not automatically decide which interviewer is correct.
    - Every identified contradiction must explain the disagreement.
    - Mark contradictions for human review.

    Return valid JSON with this structure:

    {{
        "contradictions": [
            {{
                "competency": "Problem Solving",
                "interviewer_opinions": [
                    "Interviewer 1: Positive observation",
                    "Interviewer 2: Negative observation"
                ],
                "explanation": "Why these observations conflict",
                "requires_human_review": true
            }}
        ],
        "unsupported_opinions": [
            {{
                "interviewer_id": "I1",
                "statement": "Candidate is technically weak",
                "reason": "No supporting example was provided"
            }}
        ]
    }}

    If no contradictions or unsupported opinions exist,
    return empty lists.
    """

    response = llm.invoke(prompt)

    content = response.content

    if isinstance(content, list):
        content = "".join(
            item.get("text", "") if isinstance(item, dict)
            else str(item)
            for item in content
        )

    start = content.find("{")
    end = content.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("Invalid contradiction detection response")

    result = json.loads(content[start:end + 1])

    contradictions = [
        Contradiction.model_validate(item)
        for item in result["contradictions"]
    ]

    return {
        "contradictions": contradictions,
        "unsupported_opinions": result["unsupported_opinions"]
    }
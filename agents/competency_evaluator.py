import json
import re

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)

COMPETENCIES = [
    "Code Quality",
    "Problem Solving",
    "Communication",
    "Ownership",
    "Scalability"
]


def extract_json_list(content):
    """Extract a JSON list from the Gemini response."""

    if isinstance(content, list):
        content = "".join(
            item.get("text", "") if isinstance(item, dict)
            else str(item)
            for item in content
        )

    content = str(content).strip()

    if not content:
        raise ValueError("Gemini returned an empty response.")

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(r"\s*```$", "", content)

    start = content.find("[")
    end = content.rfind("]")

    if start == -1 or end == -1:
        raise ValueError(
            f"No valid JSON list found in Gemini response: {content}"
        )

    try:
        result = json.loads(content[start:end + 1])

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {error}"
        ) from error

    if not isinstance(result, list):
        raise ValueError("Expected a JSON list of competency assessments.")

    return result


def contains_only_missing_evidence(evidence):
    """
    Identify evidence statements that only indicate
    that a topic was not discussed or assessed.

    Such statements must not be treated as proof
    of poor candidate performance.
    """

    missing_evidence_patterns = [
        r"\bdid not discuss\b",
        r"\bdidn't discuss\b",
        r"\bnot discussed\b",
        r"\bwas not discussed\b",
        r"\bnot mentioned\b",
        r"\bnot assessed\b",
        r"\bnot evaluated\b",
        r"\bno evidence\b",
        r"\bno discussion\b",
        r"\bnot covered\b",
        r"\bwas not evaluated\b",
        r"\bwas not assessed\b",
        r"\blimited evidence\b",
        r"\binsufficient evidence\b"
    ]

    if not evidence:
        return True

    for statement in evidence:

        statement = str(statement).lower().strip()

        if not any(
            re.search(pattern, statement)
            for pattern in missing_evidence_patterns
        ):
            return False

    return True


def evaluate_competencies(parsed_feedback, seniority):

    all_assessments = []

    # Evaluate each interviewer independently
    for interviewer in parsed_feedback:

        interviewer_id = interviewer["interviewer_id"]

        prompt = f"""
You are an objective technical interview evaluator.

Candidate seniority: {seniority}

Interviewer ID: {interviewer_id}

Interview round: {interviewer["interview_round"]}

Interview feedback:
{json.dumps(interviewer, indent=2)}

Evaluate the candidate separately for these five competencies:

1. Code Quality
2. Problem Solving
3. Communication
4. Ownership
5. Scalability

SCORING SCALE:

1 = Poor
2 = Below Expectations
3 = Meets Expectations
4 = Good
5 = Excellent

IMPORTANT EVALUATION RULES:

1. Use only explicit observations from this interviewer's feedback.

2. Do not combine feedback from different interviewers.

3. Never invent observations or supporting evidence.

4. Missing evidence must NOT be treated as negative performance.

5. If a competency was not directly evaluated, assign score null.

6. If the feedback says the candidate did not discuss a topic,
   do NOT automatically assign a low score.

7. A low score must be supported by an explicitly observed
   weakness or demonstrated failure.

8. Do not assign a score without specific supporting evidence.

9. Do not assume every interview round evaluates all five competencies.

10. Use null and "Insufficient Evidence" when evidence is inadequate.

11. Separate observed strengths from improvement areas.

12. Return exactly five entries, one for each competency.

13. For Scalability, not discussing time complexity, space complexity,
    or system scalability is NOT proof of poor scalability knowledge.

14. For Ownership, not having ownership-related observations is NOT
    proof that the candidate lacks ownership.

15. Do not convert an absence of discussion into a negative score.

16. If an observation is only about a topic not being discussed,
    use an insufficient evidence status.

RETURN FORMAT:

Return ONLY a valid JSON array.

Use this structure:

[
    {{
        "interviewer_id": "{interviewer_id}",
        "competency": "Code Quality",
        "score": 4,
        "evidence": [
            "Specific observation from the feedback"
        ],
        "strengths": [
            "Observed strength"
        ],
        "improvement_areas": [],
        "evidence_status": "Supported"
    }},
    {{
        "interviewer_id": "{interviewer_id}",
        "competency": "Scalability",
        "score": null,
        "evidence": [],
        "strengths": [],
        "improvement_areas": [],
        "evidence_status": "Insufficient Evidence"
    }}
]

Repeat the same structure for all five competencies.

Do not assign scores based on assumptions.
"""

        response = llm.invoke(prompt)

        assessments = extract_json_list(response.content)

        # Validate number of assessments
        if len(assessments) != 5:
            raise ValueError(
                f"{interviewer_id}: Expected 5 competency assessments, "
                f"but received {len(assessments)}."
            )

        # Validate competency names and duplicates
        returned_competencies = [
            item.get("competency") for item in assessments
        ]

        if (
            len(set(returned_competencies)) != 5
            or set(returned_competencies) != set(COMPETENCIES)
        ):
            raise ValueError(
                f"{interviewer_id}: Gemini returned missing, duplicate "
                "or invalid competencies."
            )

        # Validate each competency assessment
        for item in assessments:

            item["interviewer_id"] = interviewer_id

            competency = item["competency"]

            evidence = item.get("evidence") or []
            strengths = item.get("strengths") or []
            improvements = item.get("improvement_areas") or []

            score = item.get("score")
            evidence_status = item.get("evidence_status")

            # Ensure list fields are valid
            if not isinstance(evidence, list):
                evidence = []

            if not isinstance(strengths, list):
                strengths = []

            if not isinstance(improvements, list):
                improvements = []

            # Convert evidence to strings
            evidence = [
                str(statement).strip()
                for statement in evidence
                if str(statement).strip()
            ]

            # Check for missing or insufficient evidence
            missing_evidence = (
                not evidence
                or score is None
                or evidence_status == "Insufficient Evidence"
                or contains_only_missing_evidence(evidence)
            )

            if missing_evidence:

                item["score"] = None
                item["evidence"] = []
                item["strengths"] = []
                item["improvement_areas"] = []
                item["evidence_status"] = "Insufficient Evidence"

            else:

                # Validate numerical score
                try:
                    score = float(score)

                except (TypeError, ValueError):
                    raise ValueError(
                        f"{interviewer_id}: Invalid score for "
                        f"{competency}."
                    )

                if not 1 <= score <= 5:
                    raise ValueError(
                        f"{interviewer_id}: Score for {competency} "
                        "must be between 1 and 5."
                    )

                item["score"] = score
                item["evidence"] = evidence
                item["strengths"] = strengths
                item["improvement_areas"] = improvements
                item["evidence_status"] = "Supported"

            all_assessments.append(item)

    return all_assessments
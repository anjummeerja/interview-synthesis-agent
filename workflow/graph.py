from typing import TypedDict
from langgraph.graph import StateGraph, END

from models.schemas import InterviewerFeedback

from agents.feedback_parser import parse_feedback
from agents.competency_evaluator import evaluate_competencies
from agents.contradiction_detector import detect_contradictions
from agents.score_reconciler import reconcile_scores
from agents.recommendation_agent import generate_recommendation


# --------------------------------------------------
# 1. DEFINE WORKFLOW STATE
# --------------------------------------------------

class InterviewState(TypedDict, total=False):

    candidate: dict
    parsed_feedback: list
    assessments: list
    contradictions: list
    unsupported_opinions: list
    scorecard: dict
    recommendation: dict


# --------------------------------------------------
# 2. FEEDBACK PARSER NODE
# --------------------------------------------------

def feedback_parser_node(state):

    candidate = state["candidate"]

    parsed = []

    for interviewer in candidate["interviewers"]:

        # Convert dictionary into Pydantic model
        feedback_obj = InterviewerFeedback.model_validate(interviewer)

        # Parse interviewer feedback
        result = parse_feedback(feedback_obj)

        parsed.append(result)

    return {
        "parsed_feedback": parsed
    }


# --------------------------------------------------
# 3. COMPETENCY EVALUATOR NODE
# --------------------------------------------------

def competency_evaluator_node(state):

    candidate = state["candidate"]

    assessments = evaluate_competencies(
        state["parsed_feedback"],
        candidate["seniority"]
    )

    return {
        "assessments": assessments
    }


# --------------------------------------------------
# 4. CONTRADICTION DETECTOR NODE
# --------------------------------------------------

def contradiction_detector_node(state):

    result = detect_contradictions(
        state["parsed_feedback"]
    )

    return {
        "contradictions": result["contradictions"],
        "unsupported_opinions": result["unsupported_opinions"]
    }


# --------------------------------------------------
# 5. SCORE RECONCILER NODE
# --------------------------------------------------

def score_reconciler_node(state):

    scorecard = reconcile_scores(
        state["assessments"]
    )

    return {
        "scorecard": scorecard
    }


# --------------------------------------------------
# 6. RECOMMENDATION NODE
# --------------------------------------------------

def recommendation_node(state):

    recommendation = generate_recommendation(
        state["scorecard"],
        state["contradictions"]
    )

    return {
        "recommendation": recommendation
    }


# --------------------------------------------------
# 7. BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

builder = StateGraph(InterviewState)

builder.add_node(
    "feedback_parser",
    feedback_parser_node
)

builder.add_node(
    "competency_evaluator",
    competency_evaluator_node
)

builder.add_node(
    "contradiction_detector",
    contradiction_detector_node
)

builder.add_node(
    "score_reconciler",
    score_reconciler_node
)

builder.add_node(
    "recommendation",
    recommendation_node
)


# --------------------------------------------------
# 8. DEFINE EXECUTION ORDER
# --------------------------------------------------

builder.set_entry_point("feedback_parser")

builder.add_edge(
    "feedback_parser",
    "competency_evaluator"
)

builder.add_edge(
    "competency_evaluator",
    "contradiction_detector"
)

builder.add_edge(
    "contradiction_detector",
    "score_reconciler"
)

builder.add_edge(
    "score_reconciler",
    "recommendation"
)

builder.add_edge(
    "recommendation",
    END
)


# --------------------------------------------------
# 9. COMPILE WORKFLOW
# --------------------------------------------------

interview_agent = builder.compile()


# --------------------------------------------------
# 10. RUN INTERVIEW AGENT
# --------------------------------------------------

def run_interview_agent(candidate):

    result = interview_agent.invoke({
        "candidate": candidate
    })

    return result
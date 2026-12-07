
def generate_recommendation(scorecard, contradictions=None):

    contradictions = contradictions or []

    # --------------------------------------------------
    # 1. COLLECT SUPPORTED COMPETENCY SCORES
    # --------------------------------------------------

    scores = [
        details["final_score"]
        for details in scorecard.values()
        if details["final_score"] is not None
    ]

    evaluated = len(scores)

    # --------------------------------------------------
    # 2. CHECK EVIDENCE SUFFICIENCY
    # --------------------------------------------------

    if evaluated < 3:

        return {
            "recommendation": "Insufficient Evidence",
            "average_score": None,
            "justification": (
                "Fewer than three competencies have sufficient "
                "supporting evidence. A reliable recommendation "
                "cannot be generated."
            ),
            "strengths": [],
            "improvement_areas": [],
            "human_review_required": True
        }

    # --------------------------------------------------
    # 3. CALCULATE AVERAGE SCORE
    # --------------------------------------------------

    average_score = round(
        sum(scores) / len(scores), 2
    )

    # --------------------------------------------------
    # 4. GENERATE HIRING RECOMMENDATION
    # --------------------------------------------------

    if average_score >= 4.2:
        recommendation = "Strong Hire"

    elif average_score >= 3.5:
        recommendation = "Lean Hire"

    elif average_score >= 2.5:
        recommendation = "Lean Reject"

    else:
        recommendation = "Strong Reject"

    # --------------------------------------------------
    # 5. IDENTIFY STRENGTHS AND IMPROVEMENT AREAS
    # --------------------------------------------------

    strengths = []
    improvements = []

    for competency, details in scorecard.items():

        score = details["final_score"]

        # Ignore competencies without sufficient evidence
        if score is None:
            continue

        if score >= 4:
            strengths.append(competency)

        elif score < 4:
            improvements.append(competency)

    # --------------------------------------------------
    # 6. GENERATE JUSTIFICATION
    # --------------------------------------------------

    justification = (
        f"Candidate's average competency score is "
        f"{average_score}/5 based on {evaluated} supported "
        f"competencies. Recommendation: {recommendation}."
    )

    if strengths:
        justification += (
            f" Strong areas: {strengths}."
        )

    if improvements:
        justification += (
            f" Areas requiring improvement: {improvements}."
        )

    # --------------------------------------------------
    # 7. DETERMINE HUMAN REVIEW REQUIREMENT
    # --------------------------------------------------

    human_review_required = True
    # --------------------------------------------------
    # 8. RETURN FINAL RECOMMENDATION
    # --------------------------------------------------

    return {
        "recommendation": recommendation,
        "average_score": average_score,
        "justification": justification,
        "strengths": strengths,
        "improvement_areas": improvements,
        "human_review_required": human_review_required
    }

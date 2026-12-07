
COMPETENCIES = [
    "Code Quality",
    "Problem Solving",
    "Communication",
    "Ownership",
    "Scalability"
]


def reconcile_scores(assessments):

    scorecard = {}

    for competency in COMPETENCIES:

        scores = []
        evidence = []
        strengths = []
        improvements = []
        interviewer_scores = []

        # Collect assessments from each interviewer
        for assessment in assessments:

            if assessment["competency"] != competency:
                continue

            interviewer_id = assessment["interviewer_id"]
            score = assessment["score"]

            supported = (
                assessment["evidence_status"] == "Supported"
                and score is not None
                and bool(assessment["evidence"])
            )

            interviewer_scores.append({
                "interviewer_id": interviewer_id,
                "score": score if supported else None,
                "status": (
                    "Supported"
                    if supported
                    else "Insufficient Evidence"
                ),
                "evidence": assessment["evidence"]
            })

            if supported:

                scores.append(score)

            evidence.extend(assessment["evidence"])
            strengths.extend(assessment["strengths"])
            improvements.extend(assessment["improvement_areas"])

        # Calculate reconciled score
        final_score = (
            round(sum(scores) / len(scores), 2)
            if scores else None
        )

        # Remove duplicate observations while preserving order
        evidence = list(dict.fromkeys(evidence))
        strengths = list(dict.fromkeys(strengths))
        improvements = list(dict.fromkeys(improvements))

        scorecard[competency] = {

            "final_score": final_score,

            "number_of_supported_assessments": len(scores),

            "interviewer_scores": interviewer_scores,

            "evidence": evidence,

            "strengths": strengths,

            "improvement_areas": improvements,

            "status": (
                "Evaluated"
                if scores
                else "Insufficient Evidence"
            )
        }

    return scorecard

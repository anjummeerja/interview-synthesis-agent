
import streamlit as st
import pandas as pd
import json

from workflow.graph import run_interview_agent


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Interview Synthesis Agent",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 AI Interview Evaluation & Candidate Synthesis Agent")

st.write(
    "An AI-powered platform for standardized, "
    "evidence-based technical interview evaluation."
)

st.divider()


# --------------------------------------------------
# 2. CANDIDATE INFORMATION
# --------------------------------------------------

st.header("1. Candidate Information")

candidate_id = st.text_input("Candidate ID")

role = st.text_input(
    "Job Role",
    placeholder="Software Engineer"
)

seniority = st.selectbox(
    "Seniority Level",
    ["Junior", "Mid-Level", "Senior"]
)


# --------------------------------------------------
# 3. INTERVIEWER INFORMATION
# --------------------------------------------------

st.header("2. Interviewer Feedback")

number_of_interviewers = st.selectbox(
    "Number of Interviewers",
    [2, 3, 4]
)

interviewers = []

rounds = [
    "Coding",
    "System Design",
    "Technical",
    "Cultural Fit",
    "Behavioral"
]

for i in range(number_of_interviewers):

    st.subheader(f"Interviewer {i + 1}")

    interviewer_id = st.text_input(
        "Interviewer ID",
        value=f"I{i + 1}",
        key=f"id_{i}"
    )

    interview_round = st.selectbox(
        "Interview Round",
        rounds,
        key=f"round_{i}"
    )

    feedback = st.text_area(
        "Interview Feedback",
        placeholder="Enter detailed interviewer observations...",
        key=f"feedback_{i}"
    )

    interviewers.append({
        "interviewer_id": interviewer_id,
        "interview_round": interview_round,
        "feedback": feedback,
        "ratings": None
    })

    st.divider()


# --------------------------------------------------
# 4. SUBMIT AND EVALUATE
# --------------------------------------------------

if st.button("🚀 Evaluate Candidate", type="primary"):

    if not candidate_id.strip() or not role.strip():

        st.error("Please enter candidate ID and job role.")

    elif any(not item["feedback"].strip() for item in interviewers):

        st.error("Please enter feedback for every interviewer.")

    elif any(not item["interviewer_id"].strip() for item in interviewers):

        st.error("Please enter an ID for every interviewer.")

    elif len(set(item["interviewer_id"] for item in interviewers)) != len(interviewers):

        st.error("Each interviewer must have a unique ID.")

    else:

        candidate = {
            "candidate_id": candidate_id,
            "role": role,
            "seniority": seniority,
            "interviewers": interviewers
        }

        try:

            with st.spinner("Analyzing interview feedback..."):

                result = run_interview_agent(candidate)

            st.success("Candidate evaluation completed!")

            st.divider()


            # --------------------------------------------------
            # 5. COMPETENCY EVALUATION MATRIX
            # --------------------------------------------------

            st.header("3. Competency Evaluation Matrix")

            scorecard = result["scorecard"]

            rows = []

            for competency, details in scorecard.items():

                row = {
                    "Competency": competency
                }

                interviewer_scores = details.get(
                    "interviewer_scores", []
                )

                for interviewer in interviewers:

                    interviewer_id = interviewer["interviewer_id"]

                    matching_score = next(
                        (
                            item["score"]
                            for item in interviewer_scores
                            if item["interviewer_id"] == interviewer_id
                        ),
                        None
                    )

                    row[interviewer_id] = (
                        matching_score
                        if matching_score is not None
                        else "N/A"
                    )

                row["Reconciled Score"] = (
                    details["final_score"]
                    if details["final_score"] is not None
                    else "N/A"
                )

                row["Evidence Status"] = details["status"]

                rows.append(row)

            st.subheader("Individual Interviewer Score Comparison")

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Reconciled scores are calculated using the average "
                "of supported interviewer scores. N/A indicates "
                "insufficient evidence."
            )


            # --------------------------------------------------
            # 6. EVIDENCE DETAILS
            # --------------------------------------------------

            st.subheader("Competency Evidence")

            for competency, details in scorecard.items():

                with st.expander(competency):

                    st.write("**Supporting Evidence**")

                    for evidence in details["evidence"]:
                        st.write(f"• {evidence}")

                    st.write("**Strengths**")

                    for strength in details["strengths"]:
                        st.write(f"• {strength}")

                    st.write("**Improvement Areas**")

                    for improvement in details["improvement_areas"]:
                        st.write(f"• {improvement}")

                    if details["status"] == "Insufficient Evidence":
                        st.info(
                            "Insufficient evidence to evaluate this competency."
                        )


            # --------------------------------------------------
            # 7. CONTRADICTION ANALYSIS
            # --------------------------------------------------

            st.header("4. Contradiction Analysis")

            contradictions = result["contradictions"]

            if contradictions:

                for item in contradictions:

                    st.warning(
                        f"⚠️ {item.competency}: {item.explanation}"
                    )

                    st.write("Interviewer Opinions:")

                    st.write(item.interviewer_opinions)

            else:

                st.success("No contradictions detected.")


            # --------------------------------------------------
            # 8. UNSUPPORTED OPINIONS
            # --------------------------------------------------

            st.header("5. Unsupported Opinions")

            unsupported = result["unsupported_opinions"]

            if unsupported:

                st.json(unsupported)

            else:

                st.success("No unsupported opinions detected.")


            # --------------------------------------------------
            # 9. HIRING RECOMMENDATION
            # --------------------------------------------------

            st.header("6. Hiring Recommendation")

            recommendation = result["recommendation"]

            st.subheader(
                f"Recommendation: {recommendation['recommendation']}"
            )

            average_score = recommendation.get("average_score")

            st.write(
                "**Average Score:**",
                f"{average_score}/5" if average_score is not None else "N/A"
            ) 

            st.write("**Justification:**")

            st.write(
                recommendation["justification"]
            )

            st.write("**Strengths:**")

            strengths = recommendation.get("strengths", [])

            if strengths:

                for strength in strengths:
                    st.write(f"✅ {strength}")

            else:

                st.write("No sufficiently supported strengths identified.")

            st.write("**Improvement Areas:**")

            improvements = recommendation.get(
                "improvement_areas", []
            )

            if improvements:

                for improvement in improvements:
                    st.write(f"⚠️ {improvement}")

            else:

                st.write("No specific improvement areas identified.")

            st.write(
                "**Human Review Required:**",
                "Yes" if recommendation.get(
                    "human_review_required", True
                ) else "No"
            )


            # --------------------------------------------------
            # 10. DOWNLOAD EVALUATION REPORT
            # --------------------------------------------------

            report = {
                "candidate_id": candidate_id,
                "role": role,
                "seniority": seniority,
                "scorecard": scorecard,

                "contradictions": [
                    item.model_dump()
                    if hasattr(item, "model_dump")
                    else item
                    for item in contradictions
                ],

                "unsupported_opinions": unsupported,

                "recommendation": recommendation
            }

            report_json = json.dumps(
                report,
                indent=4,
                ensure_ascii=False,
                default=str
            )

            st.download_button(
                label="📥 Download Evaluation Report",
                data=report_json,
                file_name=f"{candidate_id}_evaluation.json",
                mime="application/json"
            )


        except Exception as e:

            st.error(
                "Evaluation could not be completed. "
                "Please check the input and try again."
            )

            st.exception(e)

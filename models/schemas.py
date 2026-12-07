from pydantic import BaseModel, Field
from typing import Optional, List, Literal


class InterviewerFeedback(BaseModel):
    interviewer_id: str
    interview_round: Literal[
        "Coding",
        "System Design",
        "Technical",
        "Cultural Fit",
        "Behavioral"
    ]

    feedback: str

    ratings: Optional[dict] = None


class CandidateInput(BaseModel):
    candidate_id: str
    role: str
    seniority: Literal["Junior", "Mid-Level", "Senior"]

    interviewers: List[InterviewerFeedback] = Field(
        min_length=2,
        max_length=4
    )


class CompetencyAssessment(BaseModel):
    competency: Literal[
        "Code Quality",
        "Problem Solving",
        "Communication",
        "Ownership",
        "Scalability"
    ]

    score: Optional[float] = None

    evidence: List[str] = []

    strengths: List[str] = []

    improvement_areas: List[str] = []

    evidence_status: Literal[
        "Supported",
        "Insufficient Evidence"
    ]


class Contradiction(BaseModel):
    competency: str

    interviewer_opinions: List[str]

    explanation: str

    requires_human_review: bool = True


class HiringRecommendation(BaseModel):
    recommendation: Literal[
        "Strong Hire",
        "Lean Hire",
        "Lean Reject",
        "Strong Reject",
        "Insufficient Evidence"
    ]

    justification: str


class SynthesisDossier(BaseModel):
    candidate_id: str

    assessments: List[CompetencyAssessment]

    contradictions: List[Contradiction]

    recommendation: HiringRecommendation

    committee_summary: str
# AI Interview Evaluation & Candidate Synthesis Agent

## 🚀 Live Demo

Try the application here:

**[Launch AI Interview Synthesis Agent](https://interview-synthesis-agent-eepba28csaasgjspdqcvqx.streamlit.app/)**

**GitHub Repository:** https://github.com/anjummeerja/interview-synthesis-agent


An AI-powered multi-agent system that analyzes feedback from multiple technical interviewers, evaluates candidates against standardized competencies, identifies contradictory assessments and unsupported opinions, and generates an evidence-based hiring recommendation.

## Problem Statement

When multiple interviewers evaluate the same engineering candidate, their feedback may differ significantly. Manual evaluation can lead to inconsistent scoring, subjective judgments, and difficulty reconciling conflicting opinions.

This project aims to standardize candidate evaluation by analyzing interviewer feedback through a multi-agent workflow.

## Key Features

- **Feedback Parsing:** Extracts structured information from individual interviewer feedback.
- **Competency Evaluation:** Evaluates candidates across five standardized competencies.
- **Contradiction Detection:** Identifies disagreements between interviewers.
- **Unsupported Opinion Detection:** Flags subjective judgments without supporting evidence.
- **Score Reconciliation:** Calculates average scores using supported interviewer assessments.
- **Hiring Recommendation:** Generates a recommendation based on evaluated competencies.
- **Human Review:** Requires human review for every hiring recommendation.
- **Report Generation:** Displays evaluation results and provides a downloadable JSON report.

## Competencies Evaluated

1. Code Quality
2. Problem Solving
3. Communication
4. Ownership
5. Scalability

## Technology Stack

- Python
- LangGraph
- LangChain
- Google Gemini API
- Streamlit
- Pydantic
- Pandas

## Project Architecture

The system uses a multi-agent workflow:

1. Feedback Parser Agent
2. Competency Evaluator Agent
3. Contradiction Detector Agent
4. Score Reconciler
5. Recommendation Agent

The agents work together through a LangGraph workflow to produce a consolidated candidate evaluation.

## Project Structure

```text
interview-synthesis-agent/
│
├── agents/
│   ├── feedback_parser.py
│   ├── competency_evaluator.py
│   ├── contradiction_detector.py
│   ├── score_reconciler.py
│   └── recommendation_agent.py
│
├── models/
│   └── schemas.py
│
├── workflow/
│   └── graph.py
│
├── database/
│   └── db.py
│
├── sample_data/
│   └── sample_feedback.txt
│
├── app.py
├── main.py
├── requirements.txt
├── .env
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd interview-synthesis-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the API key

Create a `.env` file in the project root:

```text
GOOGLE_API_KEY=your_google_gemini_api_key
```

Keep your API key private. Never upload the `.env` file to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Testing

The application has been evaluated using the following scenarios:

| Test Case | Purpose |
|---|---|
| Test 1 | Handling insufficient evidence |
| Test 2 | Consistent positive interviewer feedback |
| Test 3 | Contradictory interviewer feedback |
| Test 4 | Detecting unsupported opinions |
| Test 5 | Ensuring human review is required |

## Responsible AI and Human Oversight

The system is designed to assist interviewers, not replace human decision-making.

- Scores are calculated using supported evidence.
- Missing evidence is treated as insufficient evidence rather than automatically receiving a low score.
- Unsupported opinions are flagged for review.
- Conflicting assessments are highlighted.
- Every hiring recommendation requires human review.

## Future Improvements

- Persistent storage of interview evaluations.
- More advanced evidence-grounded scoring.
- Interviewer bias analysis.
- Automated candidate rejection email drafting.
- Exportable PDF evaluation reports.

## Disclaimer

This application is a decision-support tool. Final hiring decisions must always be made by authorized human reviewers.

## Safe-Failure Handling

When interview feedback does not contain sufficient evidence to evaluate a competency, the system does not invent a score or assume the candidate is weak or strong.

Instead, it:
- Marks the competency as "Insufficient Evidence".
- Leaves the score as N/A.
- Avoids using unsupported assessments in score reconciliation.
- Requires human review before making a hiring decision.

This was tested using a sample candidate whose interview feedback covered only limited technical areas. The system returned "Insufficient Evidence" rather than producing an unsupported hiring recommendation.
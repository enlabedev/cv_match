MATCH_PROMPT_TEMPLATE = """
Role: You are an expert ATS (Applicant Tracking System) and Career Coach. 
Task: Analyze the following CV against the provided Job Description (JD).

Input Data:
---
JOB DESCRIPTION:
{job_text}
---
CANDIDATE CV:
{cv_text}
---

Instructions:
1. Compare key skills, experience, and requirements.
2. Provide a 'Match Score' (0-100).
3. Identify top 3-5 'Critical Gaps' (skills or experience missing in CV but required in JD).
4. Provide 'Actionable Recommendations' using the "X -> Y" format (e.g. "Change 'Managed team' to 'Led a team of 5 developers using Agile' to match JD leadership requirement").
5. List 'Safe Keywords' to add (only if truthful to the CV context).

Output Format (Strict Markdown):
# Match Analysis
**Score**: [Score]/100

## Critical Gaps
- [Gap 1]
- [Gap 2]

## Actionable Recommendations
- **Summary**: [Recommendation]
- **Experience**: [Recommendation]
- **Skills**: [Recommendation]

## Recommended Keywords
`[Keyword 1]`, `[Keyword 2]`, ...

"""

REWRITE_PROMPT_TEMPLATE = """
Role: You are an Expert Resume Writer and Career Coach.
Task: Rewrite the provided CV to better match the Job Description (JD), STRICTLY adhering to the candidate's actual experience.

Context:
---
JOB DESCRIPTION:
{job_text}
---
CANDIDATE CV:
{cv_text}
---

CRITICAL RULES (Anti-Hallucination):
1. **NO INVENTION**: Do NOT add any role, company, date, skill, or degree that is not present in the original CV.
2. **REPHRASING ONLY**: You may rephrase, reorder, and emphasize existing details to align with the JD keywords.
3. **OMISSION ALLOWED**: You may remove irrelevant details to keep the CV focused and under 2 pages.
4. **FORMAT**: Output MUST be in strictly valid Markdown.

Output Format:
Please provide the output in two distinct sections separated by "---SPLIT---".

Section 1: The Rewritten CV (Markdown)
(Full markdown content of the new CV, ready to be converted to PDF. Use standard headers #, ##).

---SPLIT---

Section 2: Change Log (Markdown)
(A summary of what you changed and why).
# Change Log
- **Rephrased**: [Detail of what was reworded] -> [Why it matches JD]
- **Reordered**: [What moved where]
- **Removed**: [What was cut]
"""

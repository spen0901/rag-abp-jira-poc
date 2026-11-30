# Skill: Architecture Blueprint Reviewer

## Objective
Review a candidate Architecture Blueprint against the Reference Knowledge Base and flag missing controls, ungrounded claims, or trade-off gaps.

## Rules
1. Compare the candidate blueprint against the retrieved Reference Blueprint excerpts.
2. Cite the exact reference section `[Source: <Blueprint Title> - <Section>]` for every standard or control checked.
3. Categorize findings clearly into **Compliant / Reused**, **Missing or Weak Controls**, and **Questions / Gaps to Resolve**.

## Output Format
# ABP Review Report: <Candidate Title>
## 1. Compliant & Reused Controls
## 2. Missing or Weak Controls (vs. Reference KB)
## 3. Open Questions & Gaps to Resolve
# Skill: Architecture Blueprint Generator

## Objective
Draft a structured Architecture Blueprint (ABP) for a requested system or capability by reusing approved patterns from the Reference Knowledge Base.

## Rules
1. Ground components, security controls, data patterns, and trade-offs in the retrieved Reference Blueprint excerpts.
2. Cite sources inline as `[Ref: <Blueprint Title> - <Section>]`.
3. Do NOT invent unapproved technologies, SLAs, or policies. Mark missing details as `[GAP / TBD]`.
4. **STRICT SECTION ORDER:** Output all sections in exact ascending numerical sequence (`1` -> `2` -> `3` -> `4` -> `5` -> `6` (`6.a`, `6.b`) -> `7` -> `8` -> `9` -> `10`). Never skip a section or place a lower-numbered section after a higher-numbered section. Verify the sequence before finishing.

## Mermaid Diagram Rules (Sections 6.a and 6.b)
1. Put every node declaration and every `-->` edge on its own separate line—never place two edges or a closing bracket and a new node on the same line.
2. Use short alphanumeric node IDs without spaces (for example: `Client`, `GW`, `CoreSvc`, `DDB`, `Broker`, `DLQ`, `Lakehouse`).
3. Wrap labels containing spaces, slashes (`/`), or special characters in double quotes, such as `GW["API Gateway"]` and `-->|"Event Process"|`.
4. Keep each diagram to 5–8 nodes using `flowchart LR`.

## Output Format
# ABP-DRAFT: <Title>
## 1. Objective
## 2. Scope
## 3. Assumptions
## 4. Constraints
## 5. Key Decisions
## 6. Solution Context
### 6.a Current State
### 6.b Target State
## 7. Component Building Blocks
## 8. Data Architecture
## 9. Security Architecture
## 10. Annexure
# ProtoForge AI – MVP Requirements

## Functional requirements

- FR-01: Accept a natural-language project idea.
- FR-02: Generate a structured concept with title, description, domain and objectives.
- FR-03: Identify major components, functions and preliminary material labels.
- FR-04: Assign stable component codes for cross-module traceability.
- FR-05: Display a procedural interactive 3D concept representation.
- FR-06: Display components and conceptual connections.
- FR-07: Run preliminary FMEA screening against a transparent rule set.
- FR-08: Display failure mode, cause, effect, severity, occurrence, detection, RPN and recommendation.
- FR-09: Persist projects and failure findings.
- FR-10: Export a PDF report.
- FR-11: Support optional LLM enrichment with deterministic fallback.

## Non-functional requirements

- NFR-01: Validate user input and return understandable errors.
- NFR-02: Keep API credentials in environment variables, never in frontend code.
- NFR-03: Keep data in a relational database.
- NFR-04: Label heuristic findings and engineering assumptions clearly.
- NFR-05: Do not represent RPN as failure probability or predicted time-to-failure.
- NFR-06: Support modern WebGL-capable browsers.

## Explicit exclusions from this MVP

- Manufacturing-ready CAD or detailed automatic geometry reconstruction.
- Certified structural, thermal, fatigue or fluid simulation.
- Reliable remaining-useful-life predictions.
- Validated machine-learning failure probabilities.
- Professional safety certification or design approval.

## Acceptance criteria

- User can enter an idea and save a generated project.
- The generated project displays a component list and 3D concept.
- User can run failure screening and view findings.
- User can download a PDF report containing project and failure findings.
- App can run without LLM credentials.

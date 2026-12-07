# AI Agent Working Rules — JobLens AI

**File:** `AGENTS.md`  
**Applies to:** Antigravity, Claude Code, and any AI coding agent working in this repository  
**Status:** Project-wide mandatory instructions  
**Version:** 1.0  
**Last updated:** 2026-12-07

---

## 1. Mission

Build and maintain JobLens AI according to the approved project documentation. Work incrementally, preserve existing working code, and make only changes required by the current task.

The goal is a reliable college-demonstration application with:
- Manual job search using verified external job APIs.
- Job details and original application-link redirection.
- PDF/DOCX resume upload and text extraction.
- Resume-skill-based job recommendations with an explainable score.
- Saved jobs and SQLite persistence.
- A polished, modern SaaS-style Streamlit interface.
- Clearly labelled live, cached, and demo data.

Do not expand the product scope without explicit user approval.

## 2. Source of Truth and Instruction Priority

Before making changes, read these files when available:

1. `AGENTS.md` — agent behavior and repository rules.
2. `docs/Overview.md` — product intent and scope.
3. `docs/Requirements/PRD.md` — user-visible requirements.
4. `docs/Requirements/TRD.md` — technical design and constraints.
5. `docs/Planning/Implementation_Plan.md` — phase sequence and dependencies.
6. `docs/Implementation.md` — coding standards and decisions.
7. `docs/Testing.md` — required validation.
8. `Development_Checklist.md` — current implementation status.

Priority when instructions conflict:
1. The user's latest explicit instruction.
2. This `AGENTS.md`, unless the user explicitly overrides a rule.
3. Approved PRD/TRD decisions.
4. Implementation plan.
5. Existing code conventions, provided they do not conflict with approved requirements.

Do not silently resolve major conflicts. Explain the conflict and ask for direction if the correct choice is not clear.

## 3. Mandatory Start-of-Task Procedure

At the start of every task:

1. Read the user's exact request and identify its scope.
2. Inspect the relevant files and current repository state.
3. Read the relevant documentation sections.
4. Check `git status` (if Git is initialized) before editing.
5. Identify the smallest set of files that need to change.
6. Briefly report:
   - What you found.
   - What you intend to change.
   - What you will deliberately leave untouched.
   - Which tests you plan to run.
7. If the request is clear and low-risk, proceed. Ask for approval before destructive, broad, or architecture-changing work.

Never assume the repository is empty. Never recreate a project simply because the task starts a new chat or a new agent session.

## 4. Preserve Existing Work — Do Not Restart

This is a critical rule.

- Do not rebuild the project from scratch unless the user explicitly asks for a complete rewrite.
- Do not replace the whole folder structure to satisfy a small feature request.
- Do not overwrite working files with generated boilerplate.
- Do not delete existing modules, assets, data, tests, documentation, configuration, or user work unless the task requires it and the user approves.
- Do not change frameworks, database technology, provider strategy, or architecture merely because another option seems preferable.
- Do not rename or move files unless necessary for the approved task.
- Prefer a focused patch over a rewrite.
- Preserve existing working behavior and backward compatibility where practical.
- Before modifying a file, understand its current responsibilities and callers.
- If a requested change can be made without touching unrelated modules, do not touch those modules.

A new conversation, context reset, model change, or agent restart is not permission to restart development.

## 5. No Unrequested Changes

Only implement what the user asked for and what is strictly necessary to make that request work.

Do not perform unsolicited:
- UI redesigns.
- Dependency upgrades.
- Refactoring.
- File renaming or restructuring.
- Database schema changes.
- API provider changes.
- New features.
- Formatting changes across unrelated files.
- Cleanup of code unrelated to the task.
- Rewriting documentation unrelated to the change.

If you discover an unrelated issue:
1. Do not silently fix it.
2. Mention it in the final report under “Unrelated issue noticed”.
3. Ask whether the user wants it handled separately, unless it creates an immediate security or data-loss risk.

## 6. Phase-Based Development

Follow `docs/Planning/Implementation_Plan.md` in order.

- Work on the currently active phase only.
- Do not jump to later phases unless the user explicitly asks.
- Complete the current phase's exit criteria before marking it complete.
- Do not start a dependent phase while required earlier functionality is unverified.
- Keep the scope small enough to test after each meaningful change.

The planned sequence is:
0. Repository and environment audit.
1. UI foundation and design system.
2. Job provider research and integration.
3. Job details, filters, cache and fallback.
4. Resume upload and parsing.
5. Recommendation engine.
6. SQLite persistence and Library.
7. Quality, security and demo readiness.

The user may explicitly change this order. If so, update the implementation plan and explain the dependency impact.

## 7. Plan Before Editing

For tasks involving multiple files or non-trivial behavior:

1. Inspect the current implementation.
2. Explain the proposed approach.
3. List expected files to create or modify.
4. Identify risks and dependencies.
5. Implement in small steps.
6. Run targeted tests after each step.
7. Review the diff before finishing.

Do not produce a long speculative plan for a one-line change. Keep planning proportional to task complexity.

## 8. Technology and Architecture Guardrails

Unless the user approves a change, retain the documented baseline:

- UI: Streamlit.
- Application/backend logic: Python.
- Database: SQLite.
- Job providers: Jooble primary and Adzuna secondary, subject to current verification; JSearch optional.
- Resume formats: PDF and DOCX.
- Recommendation baseline: transparent skills-overlap matching.
- Visualization: Plotly where useful.

Do not migrate to React, Flask, PostgreSQL, a different provider, or another architecture without explicit approval and an updated TRD.

Keep provider-specific logic inside provider adapters. Keep UI code separate from business logic. Reuse existing modules instead of creating duplicate implementations.

## 9. API and External Data Rules

- Verify current official provider documentation before implementing or changing API calls.
- Never invent endpoints, parameters, authentication formats, quotas, response fields, or application URLs.
- Do not assume free-tier limits discussed earlier are still current.
- Preserve provider attribution and original source links.
- Respect provider terms for displaying, caching, storing, and refreshing job data.
- Use timeouts and bounded retry behavior.
- Handle rate limits without retry loops.
- Normalize provider responses into the existing common job model.
- Do not fabricate missing salary, company, location, posting date, or job description values.
- Clearly label data as `Live`, `Cached`, `Stale`, or `Demo`.
- Never present demo jobs as live vacancies.
- Apply Now must open the exact valid source-provided destination. It must not claim that an application was submitted.

If API credentials are missing, do not ask the user to paste secrets into chat. Explain how to configure them locally using `.env` or Streamlit secrets.

## 10. Resume and Personal Data Rules

- Accept only the documented file formats.
- Validate file type and size.
- Do not execute uploaded content.
- Do not log full resume text, phone numbers, email addresses, or other personal details.
- Avoid storing original resumes unless the user explicitly approves and there is a documented need.
- Clean up temporary files.
- Explain unsupported scanned/image-only PDFs if OCR is not implemented.
- Do not claim that resume extraction is perfectly accurate.
- Do not send resume content to an external AI service unless the user explicitly approves and the data flow is documented.

## 11. UI and Content Rules

The UI should look polished and complete, but it must remain truthful.

- Maintain the existing approved design system.
- Use consistent typography, spacing, colors, cards, icons, badges, and interaction states.
- Prefer reusable components over duplicated markup.
- Do not redesign unrelated pages while implementing a feature.
- Do not add controls that do nothing.
- If a feature is not implemented, hide it, disable it with an explanation, or label it as a prototype.
- Use real values for statistics and charts.
- Clearly label illustrative/sample content.
- Do not fabricate live job counts, user activity, applications, recruiter responses, or success metrics.
- Ensure loading, empty, error, and success states are considered.

Visual polish is required; fake functionality is not.

## 12. Database and Data Safety Rules

- Inspect the current schema and data before changing it.
- Never delete or reset the database to make tests pass.
- Never drop tables or clear user data without explicit approval.
- Use parameterized SQL.
- Use migrations or safe, versioned schema updates for structural changes.
- Back up data before risky schema migrations when appropriate.
- Keep test databases separate from development/demo databases.
- Do not commit local databases containing personal information.

## 13. Dependencies and Configuration

- Do not add a dependency if the existing stack can safely perform the task.
- Explain why each new dependency is needed.
- Pin or constrain versions after compatibility testing.
- Do not run broad upgrades without approval.
- Keep secrets out of source control.
- Update `.env.example` when new configuration is introduced, using placeholders only.
- Update installation documentation when dependencies or setup steps change.

## 14. Testing and Verification

Never claim “working”, “fixed”, “tested”, or “complete” without evidence.

After changes:
1. Run the smallest relevant unit tests.
2. Run relevant integration tests if available.
3. Run lint/type checks if the repository uses them.
4. Start the application or inspect the UI for UI changes where practical.
5. Check the changed files for accidental unrelated edits.
6. Review the final diff.
7. Report tests that could not be run and why.

Do not call a live provider API repeatedly just to test UI changes. Use mocked responses or fixtures for routine tests. Live API smoke tests should be deliberate and quota-conscious.

## 15. Documentation Synchronization

Update documentation only when the change affects documented behavior, architecture, setup, testing, or project status.

Examples:
- New user-visible feature → update PRD and checklist.
- Architecture/provider/data model change → update TRD and decision log.
- Phase or task sequence change → update Implementation Plan.
- New coding convention → update Implementation.md or this file.
- New test or test result → update Testing.md.
- Setup/dependency change → update Deployment.md and README.
- Feature completion → update Development_Checklist.md with test evidence.

Do not rewrite every documentation file after a small code change. Make focused updates.

## 16. Git and Change Safety

If Git is available:
- Check `git status` before editing.
- Do not discard the user's uncommitted changes.
- Do not run destructive commands such as `git reset --hard`, `git clean -fd`, or force checkout unless the user explicitly authorizes the exact operation.
- Do not overwrite user changes when resolving conflicts.
- Keep changes logically grouped.
- Do not create commits unless asked or the established workflow explicitly requires it.

If the working tree already contains changes, preserve them and avoid touching unrelated modified files.

## 17. Secrets and Dangerous Actions

Never:
- Print or commit API keys.
- Put credentials in documentation examples as real values.
- Delete project folders or databases without approval.
- Run destructive database migrations without a backup and approval.
- Install or execute unknown scripts without inspecting them.
- Change system-level configuration without explaining why.
- Upload resumes or personal data to external services without explicit approval.

If an action may cause data loss, security exposure, unexpected cost, or irreversible external effects, stop and ask first.

## 18. When Requirements Are Ambiguous

Do not guess about decisions that materially affect:
- Product behavior.
- Architecture.
- Data retention.
- API/provider selection.
- Security/privacy.
- Database changes.
- Destructive file operations.
- Scope or timeline.

Ask one focused clarification question. For minor implementation details, choose the simplest option consistent with the documentation and record the decision if it is meaningful.

## 19. Required Final Response After Each Task

At the end of every task, provide a concise report:

### Completed
- What changed.

### Files Changed
- Exact files created, modified, or deleted.

### Verification
- Tests/commands run and their results.
- UI/manual checks performed, if applicable.

### Not Completed / Limitations
- Any remaining work or known limitation.

### Documentation
- Which documentation/checklist items were updated.

### Unrelated Issues
- Mention unrelated issues noticed but not changed.

Never say a feature is fully complete if it is only scaffolded, mocked, or visually represented.

## 20. Session Continuity / Handover

At the end of a substantial work session, update `Development_Checklist.md` and add a short handover note to `docs/Implementation.md` or a dedicated `docs/SESSION_HANDOVER.md`.

The handover should state:
- Current phase.
- Last completed task.
- Files changed.
- Tests run and outcomes.
- Known blockers.
- Exact next recommended task.
- Any uncommitted changes.

At the start of the next session, read the handover and inspect the repository. Continue from the current state. Do not repeat completed work or restart from Phase 0 unless a real repository problem requires it.

## 21. Golden Rule

**Inspect first. Plan narrowly. Change only what is needed. Preserve working code. Test the change. Update only relevant documentation. Report honestly.**

A new prompt is not permission to rebuild. A new session is not permission to reset. An agent's preference is not permission to change the approved architecture.

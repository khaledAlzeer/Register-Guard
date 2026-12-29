# RegisterGuard — AI-Powered Academic Advisor

**Bilingual academic planning for the AI study plan at Al-Zaytoonah University of Jordan**

[Team repository](https://github.com/loplop05/Register-Guard) · [Official v1.0.0](https://github.com/loplop05/Register-Guard/releases/tag/v1.0.0) · [Release checks](https://github.com/loplop05/Register-Guard/actions/runs/51992497020)

RegisterGuard helps students understand prerequisites and compare their proposed courses against a reviewed pilot catalog. This team project separates the decision about eligibility from the conversation that explains it. The Python Core makes the decision. The Advisor helps the student understand what to do next.

**Sanitized portfolio distribution** · Derived from the collaborative v1.0.0 release at `9d178b5479549d9cc494d23180a41a8a61eccc51`. This independent snapshot preserves project attribution and font notices. It has its own Git history. The original repository remains the source of record. No new license is granted.

The complete backend and frontend source are included. The public Catalog export and 61 synthetic single-course results are ready for local static use. Internal plan inputs, original syllabi, private indexes, evidence and traces require separate authorization.

**[Open the public static demo](https://khaledAlzeer.github.io/Register-Guard/)** — Explore the catalog and course relationships, then check a single course with an empty completed list.

## Problem and objectives

A student can know a course name without knowing its prerequisite chain, the effect of a placement exemption, or whether a rule needs further review. The project aims to make those dependencies visible, preserve the student's current selections and explain the outcome in Arabic or English. It also aims to make uncertainty explicit and limit academic answers to verified, permitted evidence.

## Key features

- Explore a 61-course catalog through the interactive CourseTree and course details.
- Compare completed and desired courses, inspect missing requirements and test hypothetical changes.
- Ask follow-up questions with an optional course context. Plan sharing requires explicit consent.
- Stream verified facts while the final reply is validated. Stop cancels the current turn.
- Recover an unread JSON or NDJSON response using the last accepted conversation revision.
- View source-specific references only where the local display policy permits them.

## Screenshots

Fresh local Edge captures on the official release, using synthetic selections and provider traffic disabled.

| Workspace | CourseTree |
| --- | --- |
| ![Dashboard](screenshots/dashboard.png) | ![Course relationships](screenshots/course-tree.png) |
| **Planner** | **Eligibility results** |
| ![Planner with synthetic choices](screenshots/planner.png) | ![Core decisions](screenshots/results.png) |
| **English Advisor** | **Arabic Advisor** |
| ![English prerequisites](screenshots/advisor-en.png) | ![Arabic catalog explanation](screenshots/advisor-ar.png) |

[Arabic mobile layout at 390 × 844](screenshots/mobile.png)

## System architecture

![Architecture and authority boundaries](architecture.png)

The React client sends a student question and any opted-in plan to FastAPI. The API validates access and the request, then routes it to deterministic guidance or the LangGraph workflow. Catalog, Core and Knowledge results are checked before a response reaches the browser. Luna is used only on the applicable authorized paths.

## Agent workflow

![Agent paths and fallback](agent-workflow.png)

1. `src/api/app.py` checks the caller, input and readiness. Request order is assigned before asynchronous preparation. Admission follows validation and capacity checks.
2. `src/api/advisor_runtime.py` resolves context and handles supported planning, catalog and local academic requests directly. An opted-out plan is excluded.
3. The production graph in `src/agent/graph.py` starts with request understanding and course resolution. Ambiguous input can lead to clarification or safe fallback. Resolved operations route to Core, catalog operations or Knowledge.
4. Eligible tool paths use bounded tool calls. The Advisor captures the draft, validates it against trusted results and renders the accepted answer or a fallback. The Knowledge path has its own evidence and display controls.
5. The gateway in `frontend/src/lib/advisorGateway.ts` validates the response and then remembers its revision. Stale turns cannot replace a newer accepted state. A lost response can recover the immediately preceding snapshot.

## Deterministic Core

`src/core/checker.py` evaluates seven-digit IDs, prerequisite coverage, completed courses and applicable academic conditions. Its outcomes include eligible, ineligible, already completed and needs review. Unknown requirements cannot establish eligibility. Recommendations are checked against the current plan, and hypothetical changes leave the saved plan unchanged.

## Retrieval and Knowledge

RG08 separates source identity, evidence selection, technical validation and display policy. The evaluated index and selector have fixed fingerprints. The local V6 projection contains 399 records across 56 educational and five limited profiles. A profile count does not guarantee that every academic question has an answer. The protected local workflow can verify source bindings and page references. Missing or unapproved evidence requires abstention. The candidate index stays inactive and academic publication remains `review_pending`.

## Technology stack

Python 3.11, FastAPI, Uvicorn, Pydantic, LangGraph 1.3.5, OpenAI SDK 3.60.0, LangChain OpenAI 1.8.5, multilingual E5 embeddings, PyMuPDF, React 19, TypeScript, Vite 7, React Flow, Dagre, Vitest and pytest. The hosted preview uses a multi-stage Node 22 and Python Docker build.

## Local installation

### Static demonstration

Use Node 22 and the checked-in public demo export. The full application code is included, but this mode uses saved Core results and disables chat.

```powershell
npm ci --prefix frontend
npm --prefix frontend run build -- --mode pages
npm --prefix frontend run preview -- --mode pages --host 127.0.0.1 --port 4173
```

Open http://127.0.0.1:4173/Register-Guard/ and select one desired course with no completed courses or extra facts. See [static mode](docs/COURSE_DEMO_PAGES.md).

### Authorized runtime

Use the official release in an authorized checkout. For this distribution, obtain the approved `data/plan` files and separately authorized Knowledge metadata, source bindings and indexes through the team. Supply them only in a private runtime. The original checkout contains restricted material.

```powershell
git clone https://github.com/loplop05/Register-Guard.git
cd Register-Guard
git switch --detach v1.0.0
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-rg08.txt
npm ci --prefix frontend
powershell -NoProfile -File scripts/start-registerguard-local.ps1 -EvaluatedIndex "<approved-index-path>" -ProjectIndex "<approved-projection-path>"
```

Use the [local startup guide](https://github.com/loplop05/Register-Guard/blob/v1.0.0/frontend/README.md) for source bindings, port overrides and validation. The local launcher defaults to backend 8018 and frontend 4188.

## Environment configuration

Use a local ignored backend environment file. The sample below contains placeholders only. Keep credentials out of the browser, Git and build output.

```dotenv
OPENAI_MODEL=gpt-6-luna
OPENAI_API_KEY=<backend-only-key-if-authorized>
RG_ADVISOR_MESSAGING=local
RG08_INDEX=<approved-evaluated-index-path>
RG08_INDEX_VERSION=evaluated
RG08_PROJECT_INFORMATION_INDEX=<approved-local-projection-path>
```

An offline demonstration should leave the key unset and block external traffic. The [protected preview](deploy/README.md) additionally requires individual accounts, exact HTTPS origin, a separate proxy secret, a persistent ledger and an explicitly approved operating cap.

## Testing and evaluation

The portfolio test subset passed **535 backend tests and 350 subtests** with approved plan files in a separate verification directory. All **118 frontend tests**, lint, typecheck and the Pages build passed. The frontend runs without the internal plan. Backend tests use the separately supplied `data/plan` files. The following commands assume those inputs and installed dependencies.

```powershell
.venv\Scripts\python.exe -m pytest -q
npm --prefix frontend run test:unit -- --maxWorkers=1
npm --prefix frontend run lint
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

[Final main CI](https://github.com/loplop05/Register-Guard/actions/runs/51992497020) passed 1,008 backend tests, 355 subtests and 118 frontend tests. Production and Pages builds, dependency checks, Python and npm audits, Docker build and hosted import passed. The focused live Advisor diagnostic improved from 87.5 to 92.5/100. That coordinator assessment covers selected examples and does not establish independent academic certification.

## Security and academic safeguards

The API isolates sessions, validates origin and access, bounds request size and rate, and enforces a 30-second deadline. The hosted preview reserves cost before provider use and retains unsettled reservations on restart. A single worker owns the file ledger. Raw drafts and protected sources remain outside the public response. Core decisions cannot be overridden by generated text.

## Known limitations

The product is advisory. It cannot confirm seats, timetable compatibility, registration or official academic decisions. Full academic review and broad publication remain pending. The protected demonstration requires approved sources. The static Pages mode uses saved single-course results with an empty completed list and disables the AI Advisor. A large JavaScript bundle warning remains.

## Team contributions

- **Khaled Alzeer** — Knowledge engineering, course and source reconciliation, evidence validation, bilingual guidance, evaluation, streaming and revision recovery, final technical coordination and deployment preparation.
- **Ammar Al-Haroun** — Core, architecture, API integration, OpenAI migration, security, integration and official release coordination.
- **Abdullah Abutaleb** — Agent workflow, conversational reasoning, QA automation, Advisor evaluation and independent technical review.

The original project records also credit Mohammad with Planner and Results coordination and identify Rakan for Agent test consolidation. Those assignments are distinct from verified implementation authorship. The original repository preserves [team authorship](https://github.com/loplop05/Register-Guard/graphs/contributors), upstream notices and the [release history](https://github.com/loplop05/Register-Guard/releases/tag/v1.0.0). This portfolio describes a shared project.

## Demonstrations

**[Public static demo](https://khaledAlzeer.github.io/Register-Guard/)** — Live on GitHub Pages. Explore the 61-course catalog and CourseTree, or select Data Structures (0112212) with no completed courses or extra facts. The saved Core result identifies Object Oriented Programming (0112220) as a missing prerequisite. Live messaging is disabled in this demo.

[Online CourseTree](screenshots/Online-CourseTree.png) · [Saved eligibility result](screenshots/Online-Results.png) · [Arabic mobile view](screenshots/Online-Advisor-AR.png) · [Manual deployment](https://github.com/khaledAlzeer/Register-Guard/actions/runs/52566700138)

**[Protected Modal catalog preview](https://kalzyr61--registerguard-catalog.us-east.modal.run/Register-Guard/)** — Individual sign-in required. This read-only deployment serves the approved static export. It supports the Catalog, CourseTree, Planner and saved single-course eligibility results. Live messaging and academic retrieval are disabled.

[Hosted CourseTree](screenshots/Modal-CourseTree.png) · [Saved Planner result](screenshots/Modal-Results.png) · [Arabic mobile view](screenshots/Modal-Advisor-AR.png)

Open the protected link in Edge and sign in with your individual preview account. The instructor and team each have separate access. Obtain your credentials privately from the coordinator. Allow a few seconds for the first request after idle. Direct navigation and links from other sites reach the sign-in prompt. The preview rejects foreign origins, cross-site embeds and message requests.

On 29 December 2026, all six accounts passed authentication and rejected cross-account passwords. Edge verified the 61-course Planner, CourseTree and Arabic mobile layout. The first authenticated request after deployment took 4.13 seconds. This was one observation, not a latency guarantee.

**Interactive Advisor** — Available in the authorized local setup. The offline screenshots above show that version. Hosted AI requires source-owner authorization for the private data and provider payloads. The hosting allowance is reserved and no hosted AI calls have been made.

The [Modal adapter](deploy/modal_catalog.py) serves only the reviewed Pages build. To reproduce it, use the Pages build instructions above and check that `frontend/dist` contains only the public export. Use a private Modal secret for individual accounts. The app uses one CPU container at most, 3 GiB memory and scales to zero after 20 seconds idle. The adapter pins the official preview hostname and secret name. Set your own exact HTTPS origin and secret name before deploying a separate instance. Keep private files outside the build directory.

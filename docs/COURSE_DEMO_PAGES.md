# GitHub Pages course demo

This site is a **course presentation**, not university registration software.
The portfolio demo is prepared for local review. Deployment is pending.

GitHub Pages hosts static files and cannot run the Python API. The Pages build
therefore exports a public catalog and one saved Core result per course using
`python -m scripts.export_pages_demo`. Each result uses a synthetic request:
no completed courses, exactly one desired course, no message, and no academic
facts. The browser rejects any other eligibility request and explains the
limit. It does not calculate a new eligibility status or send a request to
`/api/v1`.

The AI Advisor remains disabled, and no RG-08 evidence or citations are
published. The full local version still uses FastAPI, the deterministic Core,
and the existing gated Advisor. The independent K2/K3 evidence review and
student-facing release gate remain separate from this course demo.

## Verify locally

The approved public export is bundled in frontend/public/demo. With Node 22, run:

    npm ci --prefix frontend
    npm --prefix frontend run build -- --mode pages
    npm --prefix frontend run preview -- --mode pages --host 127.0.0.1 --port 4173

Open http://127.0.0.1:4173/Register-Guard/ and use hash navigation. The build has no deployment workflow.

# CI/CD Learning Project

A tiny Flask API with a real CI/CD pipeline on **GitHub Actions**. The app is deliberately simple
so you can focus on the pipeline, not the code.

```
 push / PR ──► CI:  Lint ──► Test (3 Python versions) ──► Docker build + smoke test
 tag v1.2.3 ─► CD:  Test ──► Push image to ghcr.io ──► Release ──► Staging ──► (approval) ──► Production
```

## Project layout

| Path | What it is |
|---|---|
| `app/calculator.py` | Pure functions (easy to unit-test) |
| `app/main.py` | Flask API: `/`, `/health`, `/calc/<op>?a=&b=` |
| `tests/` | pytest unit + API tests |
| `Dockerfile` | Container image for deployment |
| `Makefile` | Run the CI steps locally (`make ci`) |
| `.github/workflows/ci.yml` | **CI**: runs on every push / pull request |
| `.github/workflows/cd.yml` | **CD**: runs when you push a version tag |

## 1. Run it locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
make install        # or: pip install -r requirements-dev.txt
make test           # run tests with coverage
make lint           # code style checks
make run            # http://localhost:8000/calc/add?a=2&b=3
make docker-build && make docker-run   # needs Docker
```

## 2. Put it on GitHub

```bash
git init && git add . && git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<you>/cicd-learning-project.git
git push -u origin main
```

Open the **Actions** tab on GitHub and watch the CI workflow run.

## 3. Learning path — do these exercises in order

### Level 1: CI basics
1. **Watch a green build.** Open the Actions tab, click into each job, read the logs.
2. **Break a test.** Change `add` to return `a + b + 1`, push, and watch CI go red. Fix it.
3. **Break the linter.** Add an unused `import os` to `calculator.py`, push, see the Lint job fail
   (and notice Test/Docker never ran because of `needs:`).
4. **Pull request flow.** Create a branch, push it, open a PR. See checks appear on the PR.
5. **Branch protection.** Settings → Branches → add a rule for `main` requiring the CI checks to pass.
   Now try to merge a failing PR.

### Level 2: Better pipelines
6. **Add a feature with a test.** Add a `power` operation + tests. TDD: write the test first, watch it fail.
7. **Coverage gate.** CI fails under 80% coverage (`--cov-fail-under=80`). Add untested code and see it trip.
8. **Matrix builds.** Add `os: [ubuntu-latest, windows-latest]` to the test matrix.
9. **Artifacts.** Download `coverage-report` from a finished run's summary page.
10. **Caching.** Compare run times with and without `cache: pip`.

### Level 3: CD
11. **Cut a release.**
    ```bash
    git tag v1.0.0 && git push origin v1.0.0
    ```
    Watch the CD workflow publish an image to **ghcr.io** (see your repo's *Packages*) and create a Release.
12. **Run the published image:** `docker run -p 8000:8000 ghcr.io/<you>/cicd-learning-project:v1.0.0`
    then open `/` — the version shows `v1.0.0`.
13. **Manual approval.** Settings → Environments → `production` → add yourself as a required reviewer.
    Tag `v1.0.1` and approve the production deploy by hand.
14. **Real deployment.** Replace the simulated deploy steps with a real target, e.g.
    Render / Fly.io / Railway (free tiers), or a VPS via SSH. Store credentials in
    Settings → Secrets and use them as `${{ secrets.MY_SECRET }}`.
15. **Post-deploy smoke test.** After deploying, `curl` the live `/health` endpoint and fail the job if it's down.

### Level 4: Going further
- Add security scanning (`pip-audit`, Trivy on the Docker image, or GitHub's CodeQL).
- Add Dependabot (`.github/dependabot.yml`) to auto-open dependency update PRs.
- Rebuild the same pipeline in **GitLab CI** or **Jenkins** to compare tools.
- Deploy to Kubernetes (kind/minikube locally) with a Helm chart.

## Key concepts cheat sheet

| Term | Meaning |
|---|---|
| **Workflow** | A YAML file in `.github/workflows/` |
| **Trigger (`on:`)** | What starts it: push, pull_request, tag, schedule, manual |
| **Job** | A group of steps on one fresh machine (runner); jobs run in parallel unless linked by `needs:` |
| **Step** | One command (`run:`) or reusable action (`uses:`) |
| **Matrix** | Run the same job with different variables (versions, OSes) |
| **Artifact** | A file saved from a run (reports, builds) |
| **Secret** | Encrypted value (API keys) injected at runtime |
| **Environment** | Named deploy target (staging/prod) with its own secrets and approval rules |
| **Continuous Delivery** | Every change is *ready* to release; a human presses the button |
| **Continuous Deployment** | Every passing change is released automatically |

# GitHub Actions lab: running your UI and API tests automatically

**Session:** CI/CD hands-on

**Works on:** Windows 11, VS Code, Git and your own `playwright-automation` repository on GitHub

---

## What you'll do

By the end of this lab you'll have:

1. Stored test settings and credentials safely in GitHub, so they're **never** written in your code
2. Created **two workflows** in your repository: one for **UI tests** and one for **API tests**
3. Seen both workflows run automatically on a pull request
4. Broken a test on purpose, then read the failure, downloaded the HTML report and opened the Playwright trace
5. Fixed the test, merged the pull request and run a workflow manually

### Why this matters

Tests that only run on someone's laptop get forgotten. A **CI (continuous integration)** pipeline runs your tests automatically every time code changes, on a clean machine, and shows the result to everyone. That's when automation starts paying off.

---

## Key terms

| Term | What it means |
|---|---|
| **Workflow** | An automated process defined in a YAML file inside `.github/workflows/` |
| **Trigger (`on`)** | The event that starts a workflow, such as a pull request, a push or a schedule |
| **Job** | A set of steps that run together on one machine |
| **Runner** | The virtual machine GitHub provides to run a job. We use `ubuntu-latest` (Linux) |
| **Step** | One action in a job, either a ready-made action (`uses:`) or a command (`run:`) |
| **Artifact** | A file saved from a run, such as a test report, so you can download it afterwards |
| **Secret** | An encrypted value, such as a password or token. GitHub hides it in logs |
| **Variable** | A non-sensitive setting, such as a URL, stored in GitHub rather than in the code |

---

## Check you're ready

Before starting, confirm your repository has everything from previous hands-on.

### Required files

Your repository should contain at least:

```
playwright-automation/
├── requirements.txt
├── pytest.ini
└── tests/
    ├── ui/
    │   └── test_*.py      (your UI tests)
    └── api/
        ├── conftest.py    (your API fixture)
        └── test_*.py      (your API tests)
```

`requirements.txt` must include these packages:

```
pytest
pytest-playwright
pytest-html
```

Your API fixture in `tests/api/conftest.py` must read the base URL and token from **environment variables**, for example:

```python
base_url=os.environ["API_BASE_URL"]
extra_http_headers={"Authorization": f"Bearer {os.environ['API_TOKEN']}"}
```

> **Never write a real token or password directly in your code.** Anything committed to Git stays in the history, even if you delete it later. In this lab, GitHub supplies these values to the tests instead.

### Make sure your tests pass locally

Open your repository in VS Code, then open the terminal. Make sure your branch is up to date and your virtual environment is active:

```powershell
git switch main
git pull
.venv\Scripts\Activate.ps1
```

Run both suites, using the values given to you:

```powershell
pytest tests/ui --base-url "<practice app URL>"

$env:API_BASE_URL = "<API URL>"
$env:API_TOKEN = "<API token>"
pytest tests/api
```

✅ **Checkpoint:** Both suites pass. If they don't, fix them first or ask for the checkpoint version of the code. **CI can't fix tests that fail locally.**

---

## 1. Store settings and secrets in GitHub

The workflows need three values. We'll store them in your repository's settings, not in the code.

| Name | Type | Example value | Why this type |
|---|---|---|---|
| `BASE_URL` | Variable | The practice app URL | Not sensitive |
| `API_BASE_URL` | Variable | The practice API URL | Not sensitive |
| `API_TOKEN` | **Secret** | The API token | Sensitive, so it must be encrypted and hidden |

### 1.1 Add the secret

1. Open your repository on GitHub and click **Settings**.
2. In the left sidebar, go to **Secrets and variables → Actions**.
3. On the **Secrets** tab, click **New repository secret**.
4. Enter **Name:** `API_TOKEN` and paste the token from the trainer as the **Secret** value.
5. Click **Add secret**.

After saving, GitHub never shows the value again, not even to you. You can only replace it.

### 1.2 Add the variables

1. On the same page, switch to the **Variables** tab.
2. Click **New repository variable**, enter **Name:** `BASE_URL` and the practice app URL as the **Value**, then click **Add variable**.
3. Repeat for `API_BASE_URL` with the practice API URL.

> Names are **case-sensitive** and must match the workflow files exactly.

✅ **Checkpoint:** You have one secret (`API_TOKEN`) and two variables (`BASE_URL` and `API_BASE_URL`).

---

## 2. Create the UI test workflow

### 2.1 Create a branch

We'll add the workflows through a pull request, so you can see them check the PR itself.

```powershell
git switch -c ci/add-test-workflows
```

### 2.2 Create the workflow file

1. In VS Code's Explorer, create a folder called `.github` in the root of the repository (note the dot at the start).
2. Inside `.github`, create a folder called `workflows`.
3. Inside `workflows`, create a file called `ui-tests.yml`.

Or create them from the terminal:

```powershell
New-Item -ItemType Directory -Path .github\workflows -Force
New-Item -ItemType File -Path .github\workflows\ui-tests.yml
```

> The folder **must** be exactly `.github/workflows`. GitHub only looks for workflows there.

Paste this into `ui-tests.yml`:

```yaml
name: UI Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
  schedule:
    - cron: "0 18 * * *"  # 18:00 UTC = 2:00 am Malaysia time (UTC+8)

permissions:
  contents: read

jobs:
  ui-tests:
    runs-on: ubuntu-latest
    steps:
      - name: Check out the code
        uses: actions/checkout@v7

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.14"
          cache: "pip"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Install Playwright browser
        run: python -m playwright install --with-deps chromium

      - name: Run UI tests
        env:
          BASE_URL: ${{ vars.BASE_URL }}
        run: >
          pytest tests/ui
          --base-url "$BASE_URL"
          --browser chromium
          --tracing retain-on-failure
          --screenshot only-on-failure
          --output test-results
          --html=reports/ui-report.html
          --self-contained-html

      - name: Upload test report and traces
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v7
        with:
          name: ui-test-results
          path: |
            reports/
            test-results/
          retention-days: 7
          if-no-files-found: ignore
```

> **YAML uses indentation to show structure, like Python.** Use spaces, not tabs, and keep the indentation exactly as shown. One wrong indent is the most common reason a workflow won't start.

### 2.3 Understand what each part does

| Section | What it does |
|---|---|
| `name: UI Tests` | The name shown in the **Actions** tab |
| `push` / `pull_request` with `branches: [main]` | Runs when code is pushed to `main`, or when a pull request targets `main` |
| `workflow_dispatch` | Adds a **Run workflow** button so you can start it manually |
| `schedule` with `cron` | Runs every night. GitHub schedules use **UTC**, so `0 18 * * *` is 2:00 am Malaysia time. Scheduled runs only use the workflow file on the default branch (`main`) |
| `permissions: contents: read` | Gives the workflow read-only access to your code, which is all it needs. Granting only what's needed is good security practice |
| `runs-on: ubuntu-latest` | Uses a fresh Linux machine provided by GitHub |
| `actions/checkout` | Downloads your repository onto the runner |
| `actions/setup-python` | Installs Python 3.14. `cache: "pip"` reuses downloaded packages to speed up later runs |
| `pip install -r requirements.txt` | Installs pytest, Playwright and pytest-html, the same as you did on your laptop |
| `playwright install --with-deps chromium` | Downloads the Chromium browser **and** the Linux system libraries it needs. A fresh runner has none of these |
| `env: BASE_URL: ${{ vars.BASE_URL }}` | Passes your repository variable to the test step as an environment variable |
| `--tracing retain-on-failure` | Records a Playwright trace, but only keeps it for failed tests |
| `--screenshot only-on-failure` | Saves a screenshot when a test fails |
| `--output test-results` | Where Playwright saves traces and screenshots |
| `--html=... --self-contained-html` | Creates a single-file HTML report you can open in any browser |
| `if: ${{ !cancelled() }}` | Uploads the results **even when tests fail**, which is exactly when you need them most |
| `retention-days: 7` | Deletes the uploaded files after 7 days, so they don't use up your storage allowance |
| `if-no-files-found: ignore` | Doesn't complain when `test-results/` is empty because nothing failed |

---

## 3. Create the API test workflow (about 15 minutes)

Create a second file, `.github/workflows/api-tests.yml`, and paste in:

```yaml
name: API Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
  schedule:
    - cron: "0 18 * * *"  # 18:00 UTC = 2:00 am Malaysia time (UTC+8)

permissions:
  contents: read

jobs:
  api-tests:
    runs-on: ubuntu-latest
    steps:
      - name: Check out the code
        uses: actions/checkout@v7

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.14"
          cache: "pip"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      # No browser install needed: API tests don't open a browser

      - name: Run API tests
        env:
          API_BASE_URL: ${{ vars.API_BASE_URL }}
          API_TOKEN: ${{ secrets.API_TOKEN }}
        run: >
          pytest tests/api
          --html=reports/api-report.html
          --self-contained-html

      - name: Upload test report
        if: ${{ !cancelled() }}
        uses: actions/upload-artifact@v7
        with:
          name: api-test-results
          path: reports/
          retention-days: 7
          if-no-files-found: ignore
```

### What's different from the UI workflow

1. **No browser install step.** API tests use Playwright's request context, which sends HTTP requests without opening a browser. Skipping the browser download makes this workflow much faster.
2. **The token comes from `secrets`, not `vars`.** `${{ secrets.API_TOKEN }}` reads the encrypted secret. If the value ever appears in the log output, GitHub replaces it with `***`.
3. **No traces or screenshots,** because there's no browser. The HTML report is the main result.

### 3.1 Commit, push and open a pull request

```powershell
git add .github
git status --short
```

You should see:

```
A  .github/workflows/api-tests.yml
A  .github/workflows/ui-tests.yml
```

Then commit and push:

```powershell
git commit -m "Add GitHub Actions workflows for UI and API tests"
git push -u origin ci/add-test-workflows
```

On GitHub, click **Compare & pull request**, add a short description and click **Create pull request**. You don't need a reviewer for this one.

### 3.2 Watch the workflows run

1. Scroll to the bottom of your pull request. You'll see a checks section listing **UI Tests** and **API Tests**, each with a yellow dot while running.
2. Click **Details** next to **UI Tests**, or go to the **Actions** tab.
3. Click the **ui-tests** job and expand each step to watch the log.

Notice the API workflow usually finishes well before the UI workflow, because it doesn't install a browser. This is the test pyramid in action: API tests are faster and cheaper to run.

✅ **Checkpoint:** Both checks on your pull request show a green ✓.

If a check fails at this point, go to the [Troubleshooting](#troubleshooting) section before continuing.

---

## 4. Break a test on purpose and investigate

A green pipeline is good, but the real skill is **investigating a red one**. You'll break a UI test, then use the logs, the HTML report and the trace to find out why.

### 4.1 Break a UI test

1. Open one of your UI tests in `tests/ui`.
2. Find an assertion and change the expected value so it can't pass. For example, change an expected heading or page title to some text that doesn't appear on the page.
3. Save, commit and push to the **same branch**:

```powershell
git add tests/ui
git commit -m "Break a UI test on purpose to practise investigating failures"
git push
```

Pushing to the branch automatically re-runs the checks on your pull request.

### 4.2 Read the failure in the log

1. On your pull request, wait for **UI Tests** to show a red ✗, then click **Details**.
2. The failed step, **Run UI tests**, is expanded automatically and marked with a red ✗.
3. Scroll to the end of the step's log. pytest prints a **short test summary info** section with a line starting `FAILED`, followed by the test file, the test name and the reason.
4. Scroll up to find the full error for that test. With Playwright assertions, it shows what was **expected** and what was **actually** found on the page.

**What to notice:**
- The **Upload test report and traces** step still ran, even though the tests failed. That's the `if: ${{ !cancelled() }}` line.
- **API Tests** is still green. Separate workflows mean a UI failure doesn't hide the fact that the API is fine.

### 4.3 Download and open the HTML report

1. In the run, click **Summary** in the left sidebar.
2. Scroll down to the **Artifacts** section and click **ui-test-results** to download it as a zip file.
3. In File Explorer, right-click the zip file and choose **Extract All**.
4. Open the `reports` folder and double-click `ui-report.html` to open it in your browser.

The report lists every test with its result and duration. Click the failed test to see its error.

### 4.4 Open the Playwright trace

The trace is a step-by-step recording of the failed test: every action, the page at each moment, network calls and console messages.

1. In the extracted folder, open `test-results`. You'll find a folder named after the failed test.
2. Inside it, you'll find `trace.zip` and a screenshot of the page when the test failed.
3. Open the trace using **either** option:
   - **Option A, on your laptop:** In VS Code's terminal, with your virtual environment active, run:
     ```powershell
     playwright show-trace "<path to the extracted folder>\test-results\<test folder>\trace.zip"
     ```
   - **Option B, in the browser:** Go to [https://trace.playwright.dev](https://trace.playwright.dev) and drag `trace.zip` onto the page.
4. Click through the actions on the left. Find the failed assertion and look at what the page actually showed at that moment.

> **This is how professionals debug CI failures.** The trace shows you exactly what happened on a machine you can't see.

### 4.5 Fix the test

Change the assertion back to the correct expected value, then:

```powershell
git add tests/ui
git commit -m "Fix UI test assertion"
git push
```

✅ **Checkpoint:** Both checks on your pull request are green again.

---

## 5. Merge and run a workflow manually

### 5.1 Merge the pull request

1. On your pull request, click **Merge pull request**, then **Confirm merge**.
2. Click **Delete branch**.
3. Go to the **Actions** tab. Merging pushed to `main`, so both workflows run again on `main`.

Update your laptop:

```powershell
git switch main
git pull
git branch -d ci/add-test-workflows
```

### 5.2 Run a workflow manually

Now that the workflows are on `main`, the **Run workflow** button is available.

1. Go to the **Actions** tab.
2. In the left sidebar, click **API Tests**.
3. Click **Run workflow**, keep the branch as `main`, and click the green **Run workflow** button.
4. Refresh the page after a few seconds to see the new run appear.

This is useful when you want to re-test after the application changes, without changing any code.

✅ **Checkpoint:** You've seen workflows triggered by a pull request, a push to `main` and a manual run. The nightly schedule will run automatically from tonight.

---

## Optional challenges

1. **Add a status badge.** In the **Actions** tab, select **UI Tests**, click the **...** menu at the top right and choose **Create status badge**. Copy the Markdown into your `README.md`, commit it through a pull request, and see the live status on your repository's front page.
2. **Run only part of the suite on pull requests.** If you've marked tests with `@pytest.mark.smoke`, change the pull request run to `pytest tests/ui -m smoke` and keep the full suite for the nightly run. Hint: you'll need two jobs, or a condition based on `github.event_name`.
3. **Try another browser.** Change `chromium` to `firefox` in both the install step and the `--browser` option. Does everything still pass?

---

## After the workshop

The nightly schedule keeps running every day and uses your free Actions minutes. If you're not going to keep using the repository:

1. Go to the **Actions** tab and select the workflow in the left sidebar.
2. Click the **...** menu at the top right and choose **Disable workflow**.

You can enable it again at any time.

---

## Troubleshooting

| Problem | What to try |
|---|---|
| The workflows don't appear in the **Actions** tab at all | Check the files are in `.github/workflows/` (with the dot) and end in `.yml`. Then check the YAML indentation |
| The workflow shows a red ✗ immediately with an error about the workflow file | There's a YAML syntax error. GitHub shows the line number. It's usually a tab character or wrong indentation |
| `ERROR: Could not open requirements file` | `requirements.txt` is missing from the repository root, or wasn't committed |
| `ModuleNotFoundError` for `playwright` or `pytest_html` | The package is missing from `requirements.txt`. Add it, commit and push |
| pytest finishes with **exit code 5** | pytest found no tests. Check that test files start with `test_`, test functions start with `test_`, and the folder path in the workflow is correct |
| `KeyError: 'API_BASE_URL'` or `KeyError: 'API_TOKEN'` | The variable or secret isn't set, or the name doesn't match exactly. Check **Settings → Secrets and variables → Actions** |
| UI tests fail because a page address is wrong | Check the `BASE_URL` variable, and that your tests use relative paths such as `page.goto("/login")` |
| API tests return `401` or `403` | The `API_TOKEN` secret is wrong or has expired. Replace it with a new value from the trainer |
| Tests pass locally but fail in CI | Common causes are timing differences (CI machines can be slower), test data that only exists on your laptop, or the CI runner being unable to reach an internal application. Use the trace to see what happened |
| No **Run workflow** button | The workflow must include `workflow_dispatch` and must be on the default branch (`main`) |
| No **Artifacts** section in the run summary | The run may still be in progress, or the artifact has expired after 7 days |
| `.venv\Scripts\Activate.ps1` is blocked with a message about running scripts | Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, then try again. If your company policy blocks this, ask IT |

---

## Official references

| Topic | Official documentation |
|---|---|
| Playwright for Python in CI (GitHub Actions) | [https://playwright.dev/python/docs/ci](https://playwright.dev/python/docs/ci) |
| Playwright pytest plugin options (`--tracing`, `--screenshot`, `--output`, `--base-url`) | [https://playwright.dev/python/docs/test-runners](https://playwright.dev/python/docs/test-runners) |
| Playwright Trace Viewer | [https://playwright.dev/python/docs/trace-viewer](https://playwright.dev/python/docs/trace-viewer) |
| `actions/checkout` | [https://github.com/actions/checkout](https://github.com/actions/checkout) |
| `actions/setup-python` | [https://github.com/actions/setup-python](https://github.com/actions/setup-python) |
| `actions/upload-artifact` | [https://github.com/actions/upload-artifact](https://github.com/actions/upload-artifact) |
| GitHub Actions documentation | [https://docs.github.com/en/actions](https://docs.github.com/en/actions) |
| GitHub Actions billing and free minutes | [https://docs.github.com/en/billing/concepts/product-billing/github-actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) |

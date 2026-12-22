# Portfolio regression tests with Playwright

Python · unittest · Chromium · GitHub Actions

[Application under test](https://ganeshthatineni.github.io/Ganesh-Portfolio/) · [Manual test portfolio](https://github.com/ganeshthatineni/Manual-Testing-Portfolio)

This learning project checks whether a recruiter can explore my work, download my résumé and get accurate information from G-One. Each test starts in a separate browser context. The suite uses the public site without a login.

## What the suite checks

| Test | Expected behaviour | Manual case |
|---|---|---|
| 01 | The header and contact sections point to the current GitHub and LinkedIn profiles | Link regression |
| 02 | QA, AI / ML and Web each isolate one category. All restores the cards | M05 |
| 03 | Theme preference persists across reload | M09 |
| 04 | The résumé link downloads a file with a PDF signature | M06, download only |
| 05 | At 375 × 812 the menu closes and Experience comes into view | M11, viewport only |
| 06 | Escape closes chat and restores keyboard focus | M08 |
| 07 | G-One links to the renamed GitHub account | Link regression |
| 08 | The spoken-language reply includes Telugu and English | M02 |
| 09 | The graduation reply includes 2025 | M07, graduation only |
| 10 | The programming-language reply includes Python and Java and links to Skills | M01 / QA-01 |

## Reading a run

Open Actions → Portfolio browser tests → latest run. Review the test log and download chromium-results for screenshots and results.txt. The workflow runs on pushes to main in this test repository. After the separate portfolio site changes, use Run workflow to retest.

**QA-01 is a deliberate regression check.** The saved application script returned spoken languages for a programming question. Test 10 will fail if the deployed site still does this. Compare the screenshots for tests 08 and 10 before reporting the issue. A browser installation or network failure is an environment issue and cannot confirm QA-01.

## Run locally on Windows

From this project directory with Python 3.12 installed, run in PowerShell

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m unittest -v test_portfolio
~~~

Set SAVE_SCREENSHOTS to 1 for local screenshots. Set PORTFOLIO_URL to point at a trusted staging deployment. Keep the URL free of credentials. The link checks verify destinations without visiting external profiles.

The suite was prepared with AI assistance. Browser results belong to the workflow run for the build tested.

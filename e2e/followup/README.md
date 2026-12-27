# Sprint 4 follow-up browser checks

These 11 tests run separately from the original 20 so the two runs use fresh synthetic data.
Start in the project root with Python 3.12, free port 8001 and a disposable test environment.
The runner creates a temporary SQLite database and generates test credentials. Never point
the tests at a demo database or a live service.

```sh
python -m pip install -r requirements.txt playwright==1.62.0 tzdata
python -m playwright install chromium
python e2e/run_final.py e2e.followup.validation_checks e2e.followup.navigation_layout_checks e2e.followup.record_order_checks
```

Use `CHROMIUM_PATH` for an existing Chromium executable. For optional local screenshots
and measurements, set `QA_SCREENSHOTS` and `QA_FOLLOWUP_EVIDENCE` to output directories.
Review any captured data before sharing it. The layout run checks 14 pages, 2 themes and
3 widths. The loading test delays real API responses and samples frames while content loads.
The clinical test checks the API order for identical visit dates, including after refresh.

## Windows Edge

Run the five form tests on Windows with Microsoft Edge installed using PowerShell.

```powershell
$env:QA_WINDOWS_EDGE = "1"
python e2e/run_final.py e2e.followup.validation_checks
Remove-Item Env:QA_WINDOWS_EDGE
```

The Windows workflow launches the installed Edge channel. It verifies the browser identity
and tr-TR locale. A missing Edge installation fails setup. The locale setting applies to
the browser context, with no requirement to change the system display language.

See the [execution record](../../docs/sprint-reports/sprint4-followup-checks.md) for results and limitations.

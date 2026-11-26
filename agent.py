"""Select regression scenarios and run fixed Playwright checks."""
import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent
CASES = {
    "valid": ("SAVE10", "Coupon applied", "Total: $18.00"),
    "invalid": ("BADCODE", "Invalid coupon", "Total: $20.00"),
    "blank": ("", "Enter a coupon code", "Total: $20.00"),
}

def plan_with_model(goal):
    from openai import OpenAI

    response = OpenAI().chat.completions.create(
        model=os.environ["QA_MODEL"],
        messages=[
            {"role": "system", "content": (
                "Choose regression tests from valid, invalid, blank. "
                "Return JSON with a cases array. Include every relevant case."
            )},
            {"role": "user", "content": goal},
        ],
        response_format={"type": "json_object"},
    )
    cases = json.loads(response.choices[0].message.content)["cases"]
    if not isinstance(cases, list) or not cases or any(
        not isinstance(case, str) or case not in CASES for case in cases
    ):
        raise ValueError("Planner returned invalid scenario IDs")
    return list(dict.fromkeys(cases))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--goal", default="Check all checkout coupon scenarios")
    parser.add_argument("--mode", choices=["offline", "model"], default="offline")
    args = parser.parse_args()
    cases = plan_with_model(args.goal) if args.mode == "model" else list(CASES)
    results = []
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_PATH") or None
        )
        try:
            for case in cases:
                coupon, message, total = CASES[case]
                page = browser.new_page()
                result = {"scenario": case}
                try:
                    page.goto((ROOT / "checkout.html").as_uri())
                    page.get_by_label("Coupon code").fill(coupon)
                    page.get_by_role("button", name="Apply coupon").click()
                    expect(page.get_by_role("status")).to_have_text(message, timeout=2000)
                    expect(page.locator("#total")).to_have_text(total, timeout=2000)
                    result["status"] = "passed"
                except Exception as exc:
                    result.update(status="failed", error=str(exc))
                    screenshot = artifacts / f"{case}-failure.png"
                    try:
                        page.screenshot(path=str(screenshot))
                        result["screenshot"] = screenshot.name
                    except Exception as capture_error:
                        result["screenshot_error"] = str(capture_error)
                finally:
                    page.close()
                results.append(result)
        finally:
            browser.close()
    report = json.dumps({"mode": args.mode, "results": results}, indent=2)
    (artifacts / "report.json").write_text(report + "\n", encoding="utf-8")
    print(report)
    return int(any(result["status"] == "failed" for result in results))

if __name__ == "__main__":
    raise SystemExit(main())

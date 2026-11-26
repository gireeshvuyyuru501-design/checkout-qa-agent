# Checkout QA Agent

A local coupon-testing project in Python. In model mode, OpenAI turns a plain-English QA goal into a plan drawn from three allowed scenarios. Playwright runs the selected scenarios against a bundled checkout page and verifies the messages and prices. Offline mode runs all three scenarios without an API key.

## Run on Windows PowerShell

From the extracted checkout-qa-agent folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe agent.py
```

For model mode, set OPENAI_API_KEY in your environment and set QA_MODEL to an available OpenAI chat model that supports JSON mode. Then run:

```powershell
.\.venv\Scripts\python.exe agent.py --mode model --goal "Test a valid and an invalid checkout coupon"
```

Only the goal and scenario names go to the model. The URL, actions, and expected outcomes are defined locally. Results go to artifacts/report.json, with screenshots on assertion failure. Failed checks return a nonzero exit status.

Try changing the checkout discount to $17.00 to see the valid-coupon test fail and produce a screenshot.

## Tools

| Tool | Role |
| --- | --- |
| Python | Scenario planning, execution, and JSON reporting |
| Playwright and Chromium | Browser interactions, assertions, and failure screenshots |
| OpenAI Python SDK | Optional selection of predefined tests from a plain-English goal |
| HTML and JavaScript | Local checkout fixture |

## Regression example

With a $20.00 subtotal, applying SAVE10 should show $18.00. Changing the checkout fixture to $17.00 made only the valid-coupon check fail. Restoring $18.00 brought all three checks back to passing in the Windows offline run.

**Assertion failure showing the expected and actual total**

![Playwright regression assertion](docs/regression.png)

**Correct price restored in the checkout fixture**

![Checkout fixture showing the restored price](docs/price-restored.png)

The offline run is verified. Live model mode still needs an API-backed run.

## License

MIT. See [LICENSE](LICENSE).

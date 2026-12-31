# Bidiphar deal review: working rules

Read PLAN.md, if present, for the task and the current step (it is a private file, not in the repository).

## Code
- Every step, including crawling and downloading, is a script in `src/`. Write the script first, then run it. No step may exist only as an inline command.
- Scripts are numbered in run order and are safe to run again.
- Each script writes a log or data file showing what it did.

## Figures
- Use consolidated statements only (hop nhat), never parent-only (cong ty me / rieng). DHG and IMP have no subsidiaries, so their single set of statements is used.
- Every figure records: company, period, item, value, source file, PDF page, exact Vietnamese label.
- Values are stored in full VND as integers. Record the unit printed in the report.
- Expenses and capex are stored as positive numbers.
- A figure that cannot be found is `null` with a reason. Never estimate or fill from memory or news.
- News articles may support deal facts, never financial statement figures.

## Item definitions
| Item | Definition (Circular 200 code) |
|---|---|
| net_revenue | Net revenue (10) |
| cogs | Cost of goods sold (11) |
| selling_admin_expense | Selling (25) + administrative (26) |
| profit_before_tax | Profit before tax (50) |
| net_profit_parent | Profit after tax attributable to parent shareholders (61) |
| cash_and_deposits | Cash and equivalents (110) + short-term held-to-maturity investments (123) |
| trade_receivables | Short-term trade receivables (131), before provision |
| inventory | Net inventory (140) |
| total_assets | Total assets (270) |
| trade_payables | Short-term trade payables (311) |
| total_debt | Short-term (320) + long-term (338) borrowings and finance leases |
| equity | Owners' equity (400), including minority interest |
| depreciation_amortization | Depreciation and amortisation, cash flow statement (02) |
| operating_cash_flow | Net cash from operating activities (20) |
| capex | Purchase of fixed assets and other long-term assets (21) |

Codes may differ in 2026 reports. Match on the label and note any change of code.

## Checking
- Agent A and agent B extract independently. B must not open A's files.
- Scripts compare A with B and run accounting checks. Agent C settles differences from the PDF.
- Never overwrite an agent's original output. Corrections go to `data/verified/`.
- "Agreement" (A = B) and "accuracy" (against the manual check) are reported separately.

## Writing
- Outputs are in English. The recommendation is the analyst's decision.
- State clearly what AI did and what the analyst did.

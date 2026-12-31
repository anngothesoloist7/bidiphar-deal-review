# Bidiphar deal review: can a rejected share placement be made to work?

In April 2026, shareholders of the Vietnamese drug maker Bidiphar (HOSE: DBD) rejected a plan to sell
23.3 million new shares at VND 50,000 or more. This project explains why, and tests which terms could
work for both shareholders and an investor.

**[Read the 2-page memo](outputs/memo.pdf)** ([tiếng Việt](outputs/memo_vi.pdf)) | **[Open the model](outputs/model.xlsx)** | **[Try the interactive demo](https://anngothesoloist7.github.io/bidiphar-deal-review/)**

![Vote on the placement](docs/img/vote.svg)

## Recommendation

1. **Do not pay VND 50,000.** The shares trade at VND 41,200 (31 December 2026), and the base case returns 8.2% a year.
2. **Offer to buy 12 million shares in two stages at VND 40,000,** with a rights issue for existing holders. Pay the second half only after EU-GMP certification of the new plant. Base case: 15.3% a year.
3. **Fall back to a convertible bond** if the state shareholder refuses early dilution. Otherwise walk away.

![Returns by structure](docs/img/irr.svg)

## How it works (AI Agents involved)

![Workflow](docs/img/workflow.svg)

| Step | Script | Result |
|---|---|---|
| Find filings | `src/01_discover_reports.py` | `data/link_candidates.csv`, `data/crawl_log.csv` |
| Download and check | `src/02_download_reports.py` | `data/raw/`, `data/download_log.csv` |
| Render scanned pages | `src/03_render_pages.py` | `data/pages/` |
| Extract twice, then re-read unusual figures blind | AI agents A, B and C in Claude Code, following `src/prompts/extract.md` | `data/extracted/` |
| Compare and test | `src/04_compare_agents.py` | `outputs/comparison.csv`, `outputs/flags.csv` |
| Download prices | `src/05_fetch_prices.py` | `data/prices.csv` |
| Prepare and apply reviews | `src/06_make_check_files.py`, `src/07_verify.py` | `data/verified/`, `outputs/accuracy_report.md` |
| Build and check the model | `src/08_build_model.py`, `src/09_check_model.py` | `outputs/model.xlsx` |
| Memo, figures and demo | `src/10_make_memo.py`, `src/11_make_figures.py`, `src/12_build_demo.py` | `outputs/memo.pdf`, `docs/` |

## Run it

```bash
./setup.sh            # once
./run_all.sh          # rebuilds everything from the saved extractions in seconds
./run_all.sh --fetch  # also downloads the filings again
```

The memo and demo steps need Google Chrome. The extraction itself is done by AI agents reading page
images, so it is not part of `run_all.sh`; the results are saved in `data/extracted/`.

## Results

| Check | Result |
|---|---|
| Core figures where agents A and B agree | 196 of 196 |
| Unusual figures re-read by agent C without seeing the values | 18 of 18 match |
| Random figures checked by the analyst against the PDFs | 20 checked, 0 errors |
| Model results recalculated with separate code | 20 of 20 match |
| Demo results compared with the workbook | 12 of 12 match |

Agreement between agents is not accuracy, because they use the same model. With no errors in 20
checked figures, the true error rate could still be up to about 15%.

## Who did what

- **AI (Claude Code):** wrote the code, extracted the figures, proposed the assumptions and drafted the model and memo. A separate agent then challenged the memo and exposed modelling errors, which were fixed.
- **Analyst:** chose the deal and direction, required independent cross-checking and saved code for every step, approved the assumptions, checked the random sample and decided the recommendation.

## Limits

- Public documents only. This is an independent exercise, not a real mandate or investment advice.
- The model assumes the plant under construction at Nhon Hoi is one of the two in the proposal. If not, the base return falls to about 12%.
- It leaves out profit kept in the company, different debt levels at exit, taxes on gains and fees.
- How each shareholder voted is not published. Statements about the state fund's vote are scenarios.
- Filings are not redistributed. Links are in `data/sources.csv`; page references are in `data/deal_facts.csv`.

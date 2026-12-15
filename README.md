# LuminaTech: High Volume Isn't High Profit

[![Case Study](https://img.shields.io/badge/Case_Study-Read_the_page-111111?style=for-the-badge)](https://racheltran184.github.io/Python-Project-2/)
[![Python](https://img.shields.io/badge/Python-pandas_·_NumPy_·_statsmodels-3776AB?style=for-the-badge&logo=python&logoColor=white)](#how-to-run)

LuminaTech, a commercial lighting supplier in Australia and New Zealand, earns least on some of the things it sells most. This project uses 1.09 million ERP sales lines to find where the profit is, where it leaks, and what to do in the next 90 days.

**[Read the full case study →](https://racheltran184.github.io/Python-Project-2/)**

## The answer first

| Question | Answer | Decision |
|---|---|---|
| **Where is margin lost?** | Four low-margin product classes, two buying groups paying well under the usual price, and price-only credits worth $1.37 per $100 sold | Fix these before chasing new sales |
| **Which customers matter most?** | The 755 who order most often, with 73% of sales | Protect them, and lift the next 755 |
| **Is LED worth pushing?** | Yes: $831 gross profit a sales line against $477 for Traditional, but its credits run almost double | Find out why LED comes back, then sell to the 1,508 Traditional-only accounts |
| **Do some districts perform better?** | Regional ones earn 3 points more, mostly from what they sell | Copy their product mix, not their prices |
| **Are projects worth winning?** | They earn the same margin as normal orders, before extra service costs | Accept on cost to serve |
| **Where is effort wasted?** | Orders under $500 are 32% of orders but 2.9% of sales; half the products bring 2.4% | Move small orders online and cut the tail |
| **Is the business growing?** | This dataset can't say, because its year labels aren't real | Re-extract true dates before setting targets |

*Figures cover external customers from January to June. Average gross margin on this basis is **42.4%**.*

## Key insights

**Products**
- **70% of sales have an end date.** The company's own product list marks every Traditional item as discontinuing. LED, its replacement, is 12% of sales.
- **The biggest sellers aren't the best earners.** Five of the ten largest product classes carry 24% of sales at a 35.2% margin.
- **Roadway 01's low margin is mostly one buying group.** UtilityWorks buys 78% of it at 32.4%; sales to everyone else earn 47.1%.

**Customers**
- **Order frequency drives value.** Spend rises about one-for-one with the number of orders.
- **Range matters too.** At the same number of orders, district and buying group, a customer buying twice as many product categories spends about 40% more.
- **The deepest discounts don't go to the biggest customers.** EndUser Solutions brings 4% of sales and pays 17% less than others for the same products in similar quantities.

**Orders and credits**
- **Pricing is mostly disciplined.** Three in four tested sales lines are within 10% of the product's usual price.
- **One in ten credit notes is 87% of the leak.** Price-only credit notes over $1,000 are few, so one approval step covers most of the value.

**Markets and supply**
- **December and January run about 35% below a normal month.** The other ten months are close to level.
- **Supply is 88% local.** New South Wales ships 85% of the rest, which makes it the back-up for every other state.

The [case study](https://racheltran184.github.io/Python-Project-2/) covers all 15 insights, with a chart and a decision for each.

## What it could be worth

| Lever | Assumption | Extra gross profit per $100 of sales |
|---|---|---:|
| Lift the next fifth of customers | 10% more orders | $0.65 |
| Control price-only credits | Half of those over $1,000 stopped | $0.60 |
| Reprice or re-source four product classes | 3 points more margin on them | $0.51 |
| Sell LED to Traditional-only accounts | LED adds 5% to their spend | $0.40 |
| Renegotiate UtilityWorks | 3% higher prices, same volume | $0.30 |
| Tighten off-list discounts | Half recovered, on tested products only | $0.30 |

This is a scenario, not a forecast, and some levers overlap. The case study turns these levers into 12 actions with owners and measures, a three-year roadmap and a risk list.

## Data limits that shaped the analysis

1. **The years are random labels.** 91% of multi-line invoices carry lines dated in different years, the same rate chance would give, while day and month agree on 99.9%. Seasonality is usable; growth and year-on-year trends are not.
2. **The raw files here are cut short.** They hold 1.09 million of the 1.95 million lines first analysed, with very little after June. Monthly seasonality was read from the original full-file chart; everything else uses January to June.
3. **One file has no real costs.** In `Dataset1`, the cost column repeats the quantity, which inflates gross margin to 66%. Margins use `Dataset2` only, which covers 48% of external sales.
4. **22% of sales are intercompany or head office**, at a 12.8% margin. They are excluded.

Costs such as freight, warehousing and staff aren't in the data, so every margin is gross.

### Which results to use

The notebooks are kept as a record of how the analysis developed. Where they differ from the case study, **use the case study**.

| Topic | Earlier result | Current result |
|---|---|---|
| Sales trend | A 99% fall (Task 2); steady at about $248M a year (Task 3) | Withdrawn: the years aren't real and months are missing |
| Roadway 01, Surface 04, Troffer 02 | "Profit engines" at 71–72% (Task 2) | 34.5–38.5% on real costs |
| Project orders | A 13.7-point premium (Task 2) | No premium overall; about 2 points like for like |
| Slow-selling products | Candidates for premium pricing (Task 3) | Below-average margin, so re-cost or retire them |
| US dollar sales | A weak US market (Task 2) | 270 of 271 USD lines are sales inside the group |

## How it's built

| Step | What it does |
|---|---|
| **Task 1: Clean** | Fixes dates, codes and text; fills gaps with business rules first and statistical fallbacks last; validates codes; converts NZD and USD to AUD |
| **Task 2: First analysis** | Explores sales and margin, then runs Welch t-tests and OLS regressions |
| **Task 3: Re-check** | Tests completeness and costs, and separates intercompany sales |
| **`website_figures.py`: Final analysis** | Tests whether the years are real, then produces the case study's charted figures: same-product price comparisons, order-size economics, credit patterns, and regressions on margin and customer spend |

The margin regression uses 424,905 sales lines, weighted by sales, with errors grouped by customer. It explains 18% of line-to-line variation, so it shows direction rather than predicting a single sale. The customer spend model covers 3,664 customers with an R² of 0.83.

## Repository

| File | What it is |
|---|---|
| `index.html` | The case study page |
| `website_figures.py` | Final analysis behind the page |
| `website_figures.json` | Its output, and the data behind every chart |
| `Task 1 Clean Data.ipynb` | Cleaning pipeline; writes `dataset_cleaned.csv` |
| `Task 2 Data Analysis Workflow.ipynb` | First analysis |
| `Task 3 Re-check Before the Board.ipynb` | Re-check; writes `briefing_figures.json` |
| `briefing_figures.json` | Task 3 output, no longer used by the page |
| `Dataset1.csv.gz`, `Dataset2.csv.gz` | Raw ERP exports, compressed |
| `Metadata.xlsx` | Code lists used for validation |
| `final_exchange rate.xls` | Reserve Bank of Australia monthly exchange rates |

## How to run

1. Unzip `Dataset1.csv.gz` and `Dataset2.csv.gz` into the project folder.
2. Install the packages:
   ```bash
   pip install notebook pandas numpy matplotlib seaborn scipy statsmodels openpyxl xlrd
   ```
3. Run the **Task 1** notebook to create `dataset_cleaned.csv`.
4. Run the final analysis to recreate `website_figures.json`:
   ```bash
   python website_figures.py
   ```

Tasks 2 and 3 are optional and also read `dataset_cleaned.csv`.

## About

Built on an anonymised ERP extract from a postgraduate business analytics group project; "LuminaTech" is not the company's real name. Figures are in AUD. The findings are patterns in past sales, not proof of cause, so each change should be tested before a full rollout.

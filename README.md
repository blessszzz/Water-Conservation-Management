# Water Conservation Management
# Household Water Management
# Chennai Reservoir Water-Level Forecasting

Forecasting monthly storage levels and estimating remaining reservoir-storage days across Chennai's four major drinking-water reservoirs (**Poondi**, **Cholavaram**, **Red Hills**, and **Chembarambakkam**) to provide earlier visibility into low-storage periods.

---

## 1. Problem Statement & Objective

Chennai relies heavily on four reservoirs—**Poondi**, **Cholavaram**, **Red Hills**, and **Chembarambakkam**—for municipal water supply and has experienced severe supply shocks, such as the **2019 Day Zero crisis**. Water managers often plan releases and supply restrictions with limited forward-looking lead time.

### Goal
* Forecast monthly water levels for each reservoir at **1, 3, 5, and 10 years** ahead, with detailed reporting for the **next 12 months**.
* Compare forecasted levels against **historical seasonal normals**.
* Estimate **remaining days of reservoir storage** to anticipate low-storage months earlier.

### Target Users & Impact
* **Users:** Water-board planners, city administrators, and residents/students.
* **Impact:** Earlier warnings of low-storage months support proactive planning for supply allocation, conservation, and rationing.

---

## 2. Why AI / Machine Learning?

Reservoir levels are shaped by autoregressive persistence (prior storage), seasonal monsoon cycles, and multi-year trends. Data-driven machine learning models learn these temporal and seasonal patterns directly from historical measurements rather than relying on static rules.

### Models & Feature Engineering
* **Models Compared (4):**
  * **Seasonal Naive** (baseline: same calendar month from the previous year)
  * **Linear Regression**
  * **Random Forest**
  * **Extra Trees**
* **Features:**
  * Lagged monthly reservoir levels: **1, 2, 3, 6, and 12 months**
  * Cyclical month encodings (**sine and cosine** of month index) so December and January are represented as adjacent in time
* **Validation Strategy:**
  * **Walk-forward validation** starting from training data in **2004**, training on all data prior to each test year, evaluating on **2018**, **2019**, and **2020** separately, and averaging results across the test folds.
* **LLM Explanation Layer:**
  * A language model (**Claude**) translates model outputs into plain-language summaries for planners. **The LLM never generates numerical forecasts or metrics; all numbers come from the ML models.**

---

## 3. Data & Pre-Processing

* **Source:** Chennai Water Management Dataset (accessed via Kaggle notebook input: `https://www.kaggle.com/code/chitranjangupta/chennai-water-management/input`)
* **Variables:** Daily/historical reservoir storage measurements (in mcft) for `POONDI`, `CHOLAVARAM`, `REDHILLS`, and `CHEMBARAMBAKKAM` indexed by date.
* **Pre-Processing:**
  * Parsed dates and cast storage values to numeric types.
  * Aggregated to **monthly means**.
  * Imputed missing monthly intervals using **time interpolation** (verified in the data audit).

### Key Data Audit Facts
* **Date coverage:** `2004-01-01` to `2020-12-11`
* **Months filled by interpolation:** `{'POONDI': 0, 'CHOLAVARAM': 0, 'REDHILLS': 0, 'CHEMBARAMBAKKAM': 0}`
* **Multi-year horizon behavior:** Forecasts beyond the direct horizon (up to **10 years**) are generated **recursively**, meaning prediction errors compound over time (see the 12-month-ahead evaluation).

---

## 4. Limitations, Bias & Ethics

### Limitations
* **Missing exogenous drivers:** Only past reservoir levels and calendar features are used. Rainfall, inflow, evaporation, controlled releases, and demand are excluded, so extreme or sudden events (such as a failed monsoon or cyclone) cannot be anticipated.
* **Recursive error accumulation & mean reversion:** Long-horizon forecasts (**3, 5, and 10 years**) feed prior predictions back into subsequent steps. Uncertainty expands with horizon, and tree-based models tend to flatten toward historical averages. Treat multi-year outputs as **scenarios, not guarantees**.
* **Extrapolation limits:** Tree-based models cannot predict values outside the range observed during training.
* **Interpolation smoothing:** Where any monthly gaps are filled via interpolation (per the data audit), short-term real-world fluctuations are smoothed.
* **Short evaluation window:** Walk-forward testing covers only **2018–2020** (3 years, including the 2019 drought), resulting in wide uncertainty bounds on performance metrics.
* **Storage-only days & heuristic thresholds:**
  * Remaining shortage days are estimated without external demand data using observed dry-season storage drawdown rates (which implicitly include evaporation).
  * Estimates reflect **reservoir storage only**—excluding desalination, Krishna water transfers, and groundwater—so they represent **days of reservoir storage remaining**, not total city-wide supply duration. Sensitivity is explored via **80% and 120% demand/draw scenarios**.
  * Status labels (`below normal`, `LOW`), the **30-day** shortage threshold, and **Safe / Watch / Critical** risk tiers (**30-day** and **90-day** cutoffs) are heuristic project rules rather than official water-board standards, and the risk classifier is evaluated only on **2018–2020**.

### Bias & Fairness
* **Geographic & source specificity:** Data covers four reservoirs serving Chennai only; models and thresholds do not generalize to other cities or groundwater aquifers.
* **Historical policy encoding:** Past operational choices (such as releases and restrictions) are embedded in historical levels and may not recur under future governance.

### Privacy & Ethics
* **No personal data:** The dataset consists solely of public reservoir measurements and contains no personal or sensitive data.
* **Decision support only:** Forecasts and risk classifications are intended to **inform and support** expert water-management judgment, not serve as the sole basis for rationing or operational decisions.

---

## 5. Use of AI Tools (Declaration)

* **AI Assistant:** **Claude** was used to `[DESCRIBE: e.g., help structure the evaluation, the shortage-days method, and the app code, and to explain the rubric]`.
* **Human Verification:** All code was reviewed, executed, and verified by the team members, who can explain every component of the pipeline.
* **Pre-Trained Models:** **None.** All ML models (Scikit-learn **Linear Regression**, **Random Forest**, **Extra Trees**, and **Decision Tree** models where used) were trained from scratch on the project dataset.

---

## 6. Repository Structure & Usage

`[UPDATE THIS SECTION WITH YOUR ACTUAL FILES AND COMMANDS]`

```text
├── data/               # Raw and processed monthly reservoir datasets
├── notebooks/          # Exploratory analysis, training, and walk-forward validation
├── src/                # Preprocessing, feature engineering, forecasting, storage-days logic
├── app/                # Dashboard / application interface (if applicable)
└── README.md

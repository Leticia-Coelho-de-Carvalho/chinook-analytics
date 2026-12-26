# ◈ Chinook Intelligence | Executive Analytics

Interactive analytical application built with **Python, SQL, and Streamlit** on top of the public **Chinook** database (a digital media store). This project transforms transactional data into executive diagnostics, combining methodological rigor, defensive data engineering, and decision-oriented insights.

🔗 **Live Application:** [chinookintelligencee.streamlit.app](https://streamlit.app)

---

## Key Business Insights

* **Dead Stock:** Over **40% of the tracks available in the catalog have never generated a single sale**, raising a direct red flag regarding licensing costs and storefront visibility.
* **Revenue Concentration (Pareto):** A small fraction of the customer base accounts for the largest share of revenue, requiring close account management to prevent revenue churn.
* **True Retention via Quarterly Cohorts:** By tracking repeat purchases by acquisition cohort, it becomes clear where customer loyalty drops and where reactivation opportunities lie.
* **Actionable RFM Segmentation:** Classifies customers into strategic groups (*Champions*, *Loyal*, *Recent*, *At Risk*, and *Hibernating*) with recommended action plans and direct CSV export for commercial teams.

---

## Architecture & Technical Decisions

Rather than stopping at descriptive sales charts, the application implements business rules and engineering practices built for production environments:

1. **Defensive Data Engineering:**
   * Connects to the SQLite database in **read-only mode (`?mode=ro`)** via URI.
   * Automatically detects and adapts to both common Chinook schema variations (`InvoiceLine` vs. `invoice_items`).
   * Uses file modification timestamps (`modified_at`) for intelligent cache invalidation.
2. **Unbiased Year-over-Year (YoY) Comparison:**
   * Compares the current year against the previous year strictly within **equivalent closed months**, avoiding distortions between full and partial years.
3. **Quarterly Cohort Matrix:**
   * Distinguishes future quarters (left blank) from elapsed quarters with zero purchases (recorded as `0%`), ensuring accurate retention tracking.
4. **Tie-Safe RFM Scoring:**
   * Uses percentile ranking (`rank(pct=True, method="average")`) instead of rigid quantiles (`qcut`), preventing distribution errors when frequency or monetary values tie.
5. **Price Elasticity Simulator:**
   * Enables interactive revenue impact projections based on price changes and demand sensitivity, with full transparency regarding model assumptions.
6. **UI/UX & Accessibility:**
   * Color palette validated for dark-mode contrast and color blindness, *Plus Jakarta Sans* typography, and `prefers-reduced-motion` support.

---

## Project Structure

```text
chinook-analytics/
├── app.py              # Main application (SQL queries, business logic, and UI)
├── chinook.db          # Relational SQLite database (public Chinook dataset)
├── requirements.txt    # Project dependencies
└── README.md           # Technical and executive documentation
```

---

## Running Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Leticia-Coelho-de-Carvalho/chinook-analytics.git
   cd chinook-analytics
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the application:**
   ```bash
   streamlit run app.py
   ```

---

## Tech Stack & Workflow

* **Language & Data:** Python, SQL (SQLite), Pandas, NumPy
* **Visualization & UI:** Plotly, Streamlit, Custom CSS
* **Development Workflow:** Analytical architecture, SQL queries, and business rule validation designed and verified by me, using AI tools as development support to accelerate UI styling and code refactoring.

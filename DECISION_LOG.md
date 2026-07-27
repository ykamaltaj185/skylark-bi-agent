# Skylark Business Intelligence Agent — Decision Log

## 1. Objective

The goal was to build a conversational Business Intelligence Agent that provides founder-level insights from two live Monday.com boards:

- Deals — sales pipeline and opportunity data
- Work Orders — project execution, billing, collections, and receivables

The agent dynamically reads data from Monday.com rather than hardcoding the supplied CSV data. It handles messy records, missing values, inconsistent formats, and provides business-level context instead of only returning raw numbers.

---

## 2. Key Assumptions

### Data Sources

I treated the Monday.com boards as the source of truth after importing the supplied CSV data.

The agent reads:

- All available Deals records from the Deals board
- All available Work Order records from the Work Orders board

The agent fetches the latest data from Monday.com when a query is submitted.

### Pipeline Definition

Total pipeline is calculated as the sum of available deal values.

Open pipeline is calculated using deals whose status is classified as active/open. Closed, won, and dead opportunities are not included in the active pipeline figure.

The agent also reports deal count, status distribution, stage distribution, and the highest-value opportunities.

### Weighted Pipeline

Weighted pipeline is calculated using deal value multiplied by closure probability.

Where probability is stored as:

- High → 75%
- Medium → 50%
- Low → 25%

Numeric probability values and percentage values are also normalized where possible.

If probability data is missing or unavailable, the agent does not invent a probability and treats the missing probability as zero for weighted pipeline calculations.

### Time Periods

For queries such as "this quarter", the agent applies the current calendar quarter using the relevant deal close date.

If records do not contain a usable date, they are excluded from time-based filtering rather than being assigned an artificial date.

### Sector Matching

Sector filters are applied using normalized, case-insensitive text matching.

This allows queries such as "Mining pipeline" or "Energy pipeline" to work despite differences in capitalization or text formatting.

---

## 3. Data Resilience Decisions

The supplied data contains incomplete and inconsistent records.

The agent therefore:

- Handles null and missing values without crashing.
- Converts numeric fields where possible.
- Normalizes date fields.
- Performs case-insensitive sector matching.
- Uses "Unknown" for missing categorical values in distributions.
- Reports data quality issues alongside the answer.
- Avoids inventing missing business data.

For example, the agent can still answer a pipeline question even when some deal values or sectors are missing.

Data quality caveats are intentionally displayed so leadership users understand the limitations of the analysis.

---

## 4. Query Understanding

I chose a lightweight deterministic query-understanding approach instead of depending entirely on an external LLM for every query.

The agent identifies:

- Data source
- Business metric
- Sector
- Time period
- Whether clarification is required

Supported business areas include:

- Sales pipeline
- Deals and opportunities
- Billing
- Collections
- Receivables
- Project execution
- Leadership updates

This approach reduces API dependency, improves reliability, and makes the core business calculations deterministic and reproducible.

For ambiguous questions, the agent asks the user to clarify the requested business area.

---

## 5. Trade-offs

### Deterministic Query Logic vs. LLM-Only Agent

I chose deterministic query routing for the prototype because the assignment has a limited development window and the key business metrics are structured.

Advantages:

- Lower API cost
- Faster responses
- More predictable calculations
- No dependency on LLM availability for basic analytics
- Easier to test

Trade-off:

- Natural-language understanding is less flexible than a fully LLM-driven agent.

With more time, I would combine deterministic analytics with an LLM layer that converts more complex founder questions into structured query plans.

### Live Monday.com API vs. Local CSV Processing

I chose live Monday.com API queries as the runtime data source.

This ensures that the prototype meets the requirement to dynamically query Monday.com and avoids hardcoding the supplied CSV data.

The trade-off is that API failures or authentication issues can affect availability.

### Simple Business Formatting

Results are formatted in Indian Rupees using Cr/Lakh representations because the source business context uses INR.

This makes the output easier for leadership users to read quickly.

---

## 6. Leadership Updates Interpretation

I interpreted "leadership updates" as a concise executive summary combining sales, cash, and operations.

The leadership update includes:

- Total pipeline
- Active/open pipeline
- Number of deals
- Weighted pipeline where available
- Deal status distribution
- Work order count
- Billed amount
- Collected amount
- Receivables
- Collection rate
- Operational execution status
- Recommended actions
- Data quality caveats

The objective is to help a founder or executive understand the current business position without manually reviewing both Monday.com boards.

The recommended actions highlight areas requiring management attention, such as high-value active opportunities, outstanding receivables, incomplete data, and stalled or lost opportunities.

---

## 7. What I Would Do Differently With More Time

With additional development time, I would:

1. Add richer natural-language query understanding using an LLM with structured JSON output.
2. Add automatic clarification questions for ambiguous time periods, sectors, or metrics.
3. Build stronger entity normalization for company names and sector naming variations.
4. Add trend analysis across previous months and quarters.
5. Add pipeline conversion and win-rate analysis.
6. Improve weighted pipeline calculations using actual stage-level probabilities where reliable data is available.
7. Add cross-board relationship matching between Deals and Work Orders using deal/company identifiers.
8. Add visual charts for pipeline by sector, stage, and status.
9. Add caching and retry logic for Monday.com API failures.
10. Add automated leadership-update export to PDF or email-ready format.
11. Add unit tests for data cleaning and business calculations.
12. Improve date parsing by explicitly handling known date formats and timezone differences.

---

## 8. Technology Choice

The prototype uses Python with:

- Monday.com GraphQL API for live read-only business data
- Pandas for data cleaning and analysis
- Streamlit for the conversational web interface
- Environment variables for API credentials

This stack was selected because it enables rapid development within the assignment timeline while remaining simple to deploy and maintain.

The application is designed to be read-only with respect to Monday.com and does not modify board data.
# MarketPulse

MarketPulse is an end-to-end data engineering project that transforms raw e-commerce customer reviews into structured, queryable insights using Python, NLP techniques, and PostgreSQL.

The project focuses on designing a reliable data pipeline that ingests unstructured review data, cleans and normalizes it, applies sentiment analysis, aggregates product-level insights, and stores the results in a relational database for downstream analytics and visualization.

---

## Project Goals

- Convert raw customer review data into normalized relational tables
- Extract sentiment signals from unstructured text reviews
- Reconcile discrepancies between star ratings and textual sentiment
- Generate product-level summaries that reflect real customer experience
- Enable downstream BI and analytics through SQL-first design

---

## High-Level Pipeline

1. **Data Ingestion & Cleaning**
   - Parse raw review data from CSV/Excel
   - Normalize product identifiers, brand names, and review text
   - Remove unusable or incomplete records

2. **Sentiment Scoring**
   - Apply rule-based NLP sentiment analysis to review text
   - Generate compound sentiment scores and categorical sentiment labels
   - Detect mismatches between star ratings and textual sentiment

3. **Product-Level Aggregation**
   - Aggregate reviews by product and brand
   - Compute average sentiment, sentiment distribution, and review counts
   - Extract common praise and complaint themes
   - Generate concise, human-readable product summaries

4. **Persistence Layer**
   - Store cleaned reviews and aggregated summaries in PostgreSQL
   - Design schemas optimized for querying and analytics
   - Prepare data for BI tools and visualization platforms

---

## Key Design Decisions & Challenges

### Dataset Constraints
The available dataset contained limited brand variability. Rather than treating this as a limitation, the project was intentionally re-scoped to model a realistic scenario where a single seller offers multiple products — a common pattern in real-world e-commerce platforms.

This allowed the pipeline design to remain extensible while preserving analytical depth at the product level.

### Rating vs. Textual Sentiment Mismatch
An unexpected finding was that several reviews with high star ratings (4–5) expressed negative sentiment in the review text.

To address this, MarketPulse introduces a mechanism to:
- score textual sentiment independently of star ratings
- track rating–sentiment mismatches
- surface these inconsistencies as a signal of potential customer friction or UX issues

This mirrors real-world challenges in customer feedback analysis.

---

## Tech Stack

- **Python** — data processing, NLP, aggregation logic
- **Pandas** — data transformation and cleaning
- **NLTK / VADER** — rule-based sentiment analysis
- **PostgreSQL** — aggregation and querying / relational storage and analytics
- **Power BI** — downstream visualization (in progress)

---

## Current Status

- Core data pipeline implemented
- Sentiment scoring and aggregation complete
- PostgreSQL schema designed and populated
- BI dashboards and visual analysis in progress

---

## Future Extensions

- Real-time data ingestion from live or simulated APIs
- ML-based sentiment modeling
- Automated ETL scheduling
- Multi-brand and multi-market expansion

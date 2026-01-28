import pandas as pd
from sqlalchemy import create_engine, text

# ---- Files produced by Step 2 & Step 3 ----
REVIEWS_XL = "data/sentiment_scored_reviews.xlsx"
SUMMARIES_XL = "data/product_summaries.xlsx"

# ---- DB config (dev-only; later we can move to .env) ----
DB_USER = "marketpulse_user"
DB_PASS = "marketpulse_pw"
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "marketpulse"

DB_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize column names (Excel sometimes causes subtle naming differences).
    Example: 'reviews.text' -> 'review_text' (if you ever had dots)
    """
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]

    rename_map = {
        "reviews.text": "review_text",
        "reviews.rating": "rating",
        "reviews.date": "review_date",
    }
    df.rename(columns=rename_map, inplace=True)
    return df


def load_reviews(engine) -> int:
    df = pd.read_excel(REVIEWS_XL)
    df = standardize_columns(df)

    # Keep only columns your SQL table expects
    expected = [
        "product_id",
        "product_name",
        "brand",
        "review_text",
        "review_date",
        "rating",
        "sentiment_compound",
        "sentiment_label",
    ]

    missing = [c for c in expected if c not in df.columns]
    # rating/review_date may not exist depending on your earlier steps; allow them to be absent
    allowed_missing = {"rating", "review_date"}
    hard_missing = [c for c in missing if c not in allowed_missing]
    if hard_missing:
        raise ValueError(f"reviews file missing required columns: {hard_missing}")

    # Create any optional cols if missing
    if "rating" not in df.columns:
        df["rating"] = None
    if "review_date" not in df.columns:
        df["review_date"] = None

    df = df[expected].copy()

    # Insert into Postgres
    df.to_sql("reviews", engine, if_exists="append", index=False, method="multi", chunksize=1000)
    return len(df)


def load_product_summaries(engine) -> int:
    df = pd.read_excel(SUMMARIES_XL)
    df = standardize_columns(df)

    expected = [
        "product_id",
        "product_name",
        "brand",
        "review_count",
        "avg_sentiment",
        "pct_positive",
        "pct_neutral",
        "pct_negative",
        "pct_rating_text_mismatch",
        "top_praise_themes",
        "top_complaint_themes",
        "generated_summary",
    ]

    missing = [c for c in expected if c not in df.columns]
    # mismatch % might not exist if you didn't include rating logic in step 3
    allowed_missing = {"pct_rating_text_mismatch"}
    hard_missing = [c for c in missing if c not in allowed_missing]
    if hard_missing:
        raise ValueError(f"product_summaries file missing required columns: {hard_missing}")

    if "pct_rating_text_mismatch" not in df.columns:
        df["pct_rating_text_mismatch"] = None

    df = df[expected].copy()

    # During development, safest is to replace product_summaries each run to avoid PK conflicts.
    # If you want append/upsert later, we can do that too.
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE product_summaries;"))

    df.to_sql("product_summaries", engine, if_exists="append", index=False, method="multi", chunksize=1000)
    return len(df)


def main():
    engine = create_engine(DB_URL)

    # Optional: clear reviews table too (dev mode)
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE reviews RESTART IDENTITY;"))

    n_reviews = load_reviews(engine)
    n_summaries = load_product_summaries(engine)

    print(f"Loaded {n_reviews} rows into reviews")
    print(f"Loaded {n_summaries} rows into product_summaries")


if __name__ == "__main__":
    main()

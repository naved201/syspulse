import re
import pandas as pd

INPUT_XL = "data/sentiment_scored_reviews.xlsx"
OUTPUT_XL = "data/product_summaries.xlsx"

# --- 1) Theme design: start small, expand based on what you see in reviews ---
THEMES = {
    "quality": ["quality", "durable", "sturdy", "flimsy", "cheap", "broken", "defective"],
    "value": ["worth", "value", "price", "expensive", "cheap", "bargain"],
    "usability": ["easy", "simple", "setup", "install", "difficult", "confusing", "instructions"],
    "performance": ["works", "working", "fast", "slow", "lag", "fails", "stopped", "crashes"],
    "battery": ["battery", "charge", "charging", "power", "drains"],
    "delivery": ["shipping", "arrived", "delivery", "packaging", "damaged"],
    "support": ["support", "service", "warranty", "return", "refund", "replacement"],
}

# Precompile regex for speed + clean matching
THEME_PATTERNS = {
    theme: re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b", re.IGNORECASE)
    for theme, words in THEMES.items()
}


def tone_from_avg_sentiment(avg: float) -> str:
    if avg >= 0.35:
        return "generally satisfied"
    if avg >= 0.10:
        return "mixed but leaning positive"
    if avg >= -0.10:
        return "mixed feedback"
    return "frequent dissatisfaction"


def extract_theme_counts(texts: pd.Series) -> dict:
    """
    Count how often each theme appears across a collection of review texts.
    We count occurrences (not just presence) for stronger signal.
    """
    counts = {theme: 0 for theme in THEMES}
    for t in texts.dropna().astype(str):
        for theme, pattern in THEME_PATTERNS.items():
            counts[theme] += len(pattern.findall(t))
    return counts


def top_themes(counts: dict, k: int = 3) -> list[str]:
    ranked = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    ranked = [t for t in ranked if t[1] > 0]
    return [name for name, _ in ranked[:k]]


def make_summary(
    tone: str,
    praise: list[str],
    complaints: list[str],
    review_count: int,
    mismatch_pct: float | None,
) -> str:
    # Build readable phrases
    praise_part = ""
    if praise:
        praise_part = "Positive feedback often highlights " + ", ".join(praise) + "."

    complaint_part = ""
    if complaints:
        complaint_part = "However, recurring complaints mention " + ", ".join(complaints) + "."

    mismatch_part = ""
    if mismatch_pct is not None and mismatch_pct >= 10:
        mismatch_part = (
            f" Notably, about {mismatch_pct:.0f}% of high-star reviews still contain negative language, "
            "suggesting specific pain points despite overall satisfaction."
        )

    base = f"Based on {review_count} reviews, customers are {tone} with this product."
    # Ensure we don’t produce awkward double spaces
    summary = " ".join([base, praise_part, complaint_part]).strip()
    summary += mismatch_part
    return summary.strip()


def main():
    df = pd.read_excel(INPUT_XL)

    # --- Required columns check (assume pipeline exists, but keep it stable) ---
    required = ["product_id", "product_name", "brand", "review_text", "sentiment_compound", "sentiment_label"]
    for c in required:
        if c not in df.columns:
            raise ValueError(f"Missing required column: {c}")

    # Optional rating column (for mismatch metric)
    has_rating = "rating" in df.columns

    # --- Group by product ---
    rows = []
    for product_id, g in df.groupby("product_id", dropna=False):
        product_name = g["product_name"].iloc[0]
        brand = g["brand"].iloc[0]

        review_count = len(g)
        avg_sent = float(g["sentiment_compound"].mean())

        # label distribution
        pct_pos = 100.0 * (g["sentiment_label"] == "positive").mean()
        pct_neu = 100.0 * (g["sentiment_label"] == "neutral").mean()
        pct_neg = 100.0 * (g["sentiment_label"] == "negative").mean()

        # Theme extraction: separate praise vs complaints
        pos_texts = g.loc[g["sentiment_label"] == "positive", "review_text"]
        neg_texts = g.loc[g["sentiment_label"] == "negative", "review_text"]

        praise_counts = extract_theme_counts(pos_texts)
        complaint_counts = extract_theme_counts(neg_texts)

        praise_top = top_themes(praise_counts, k=3)
        complaints_top = top_themes(complaint_counts, k=3)

        # Optional: rating-text mismatch
        mismatch_pct = None
        if has_rating:
            # high rating but negative text sentiment
            high_rating = g["rating"].fillna(0) >= 4
            neg_text = g["sentiment_label"] == "negative"
            mismatch_pct = 100.0 * (high_rating & neg_text).mean()

        tone = tone_from_avg_sentiment(avg_sent)
        summary = make_summary(tone, praise_top, complaints_top, review_count, mismatch_pct)

        rows.append(
            {
                "product_id": str(product_id),
                "product_name": product_name,
                "brand": brand,
                "review_count": review_count,
                "avg_sentiment": avg_sent,
                "pct_positive": pct_pos,
                "pct_neutral": pct_neu,
                "pct_negative": pct_neg,
                "pct_rating_text_mismatch": mismatch_pct,
                "top_praise_themes": ", ".join(praise_top) if praise_top else "",
                "top_complaint_themes": ", ".join(complaints_top) if complaints_top else "",
                "generated_summary": summary,
            }
        )

    out = pd.DataFrame(rows)

    # Save product summaries
    out.to_excel(OUTPUT_XL, index=False)

    print(f"Saved {len(out)} product summaries to {OUTPUT_XL}")

if __name__ == "__main__":
    main()
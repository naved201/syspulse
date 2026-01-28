import pandas as pd
from nltk.sentiment import SentimentIntensityAnalyzer

INPUT_XL = "data/filtered_data.xlsx"
OUTPUT_XL = "data/sentiment_scored_reviews.xlsx"


def label_sentiment(compound: float) -> str:
    if compound >= 0.05:
        return "positive"
    elif compound <= -0.05:
        return "negative"
    return "neutral"


def main():
    # Load cleaned review data
    df = pd.read_excel(INPUT_XL)

    # Initialize VADER
    sia = SentimentIntensityAnalyzer()

    # Compute sentiment compound score
    df["sentiment_compound"] = df["review_text"].apply(
        lambda text: sia.polarity_scores(text)["compound"]
    )

    # Assign sentiment label
    df["sentiment_label"] = df["sentiment_compound"].apply(label_sentiment)

    # Save output
    df.to_excel(OUTPUT_XL, index=False)

    print(f"Saved {len(df)} rows to {OUTPUT_XL}")


if __name__ == "__main__":
    main()
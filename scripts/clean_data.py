import pandas as pd
import re

"""
Adjust input filename here. No need to touch code.
"""
INPUT_XL = "data/raw_review_data.xlsx"
OUTPUT_XL = "data/filtered_data.xlsx"


def normalize_brand(brand: str) -> str:

    brand = brand.strip()
    brand = re.sub(r"\s+", " ", brand)
    return brand


def clean_text(text: str) -> str:

    """Minimal text cleaning for NLP readiness."""

    if not isinstance(text, str):
        return ""
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def main():

    # Read Excel file
    df = pd.read_excel(INPUT_XL)

    # Select required columns
    df = df[
        [
            "asins",
            "name",
            "brand",
            "reviews.rating",
            "reviews.text",
            "reviews.date"
        ]
    ].copy()

    # Rename columns
    df.rename(
        columns={
            "asins": "product_id",
            "name": "product_name",
            "reviews.rating": "review_rating",
            "reviews.text": "review_text",
            "reviews.date": "review_date"
        },
        inplace=True,
    )

    # If ASINs are comma-separated, keep the first one
    df["product_id"] = df["product_id"].astype(str).str.split(",").str[0].str.strip()

    # Normalize brand
    df["brand"] = df["brand"].apply(normalize_brand)

    # Clean review text
    df["review_text"] = df["review_text"].apply(clean_text)

    # Drop unusable rows
    df = df[df["review_text"] != ""]
    df = df[df["product_name"].notna()]

    # Normalize product name spacing
    df["product_name"] = df["product_name"].astype(str).str.strip()

    # Write output
    df.to_excel(OUTPUT_XL, index = False)

    print(f"Saved {len(df)} rows to {OUTPUT_XL}")


if __name__ == "__main__":
    main()
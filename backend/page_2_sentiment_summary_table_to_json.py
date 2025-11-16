import pandas as pd
import json
from flask import jsonify, has_app_context
from util import debug  


def generate_sentiment_summary(data_path="banking_app_reviews_sentiment.csv"):
    # ---------- STEP 1: Load the CSV ----------
    df = pd.read_csv(data_path)

    # Normalize sentiment labels (in case of variants)
    df["Sentiment"] = df["Sentiment"].str.strip().str.lower()
    df["Sentiment"] = df["Sentiment"].replace({
        "positive": "+ve", "negative": "-ve", "pos": "+ve", "neg": "-ve"
    })

    # ---------- STEP 2: Calculate sentiment percentages ----------
    total = len(df)
    positive = len(df[df["Sentiment"] == "+ve"])
    negative = len(df[df["Sentiment"] == "-ve"])

    positive_pct = round((positive / total) * 100, 2) if total > 0 else 0
    negative_pct = round((negative / total) * 100, 2) if total > 0 else 0

    # ---------- STEP 3: Build JSON structure ----------
    summary = {
        "Total_Reviews": total,
        "Sentiment_Summary": {
            "Positive": {
                "Count": positive,
                "Percentage": positive_pct
            },
            "Negative": {
                "Count": negative,
                "Percentage": negative_pct
            }
        }
    }

    # ---------- STEP 4: Save JSON ----------
    output_json = "sentiment_summary.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=4)

    print(f"✅ Sentiment summary JSON saved to: {output_json}")
    print(json.dumps(summary, indent=4))

    # Return Flask JSON if in app context, else plain dict
    if has_app_context():
        return jsonify(summary)
    return summary


if __name__ == "__main__":
    result = generate_sentiment_summary()
    if hasattr(result, "get_json"):  # Flask Response
        printed = result.get_json()
    else:
        printed = result
    debug(json.dumps(printed, indent=4, ensure_ascii=False))

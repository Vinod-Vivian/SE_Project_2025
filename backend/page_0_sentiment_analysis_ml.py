import docx
import pandas as pd
from transformers import pipeline
from util import debug   # ✅ Import global debug utilities

# ---------- STEP 1: Extract reviews and metadata ----------
def extract_reviews_with_metadata(docx_path):
    doc = docx.Document(docx_path)
    data = []

    for para in doc.paragraphs:
        line = para.text.strip()
        # Expecting format: "Timestamp | Location | Review text | Mode"
        if "|" in line and any(city in line for city in ["Bombay", "Madras", "Bangalore", "Delhi"]):
            parts = [p.strip() for p in line.split("|")]
            if len(parts) == 4:
                timestamp, location, review_text, mode = parts
                data.append((timestamp, location, review_text, mode))
    return pd.DataFrame(data, columns=["Timestamp", "Location", "Review_Text", "Mode_Review"])

# ---------- STEP 2: Load pretrained sentiment model ----------
debug("⚙️ Loading sentiment model (DistilBERT)...")
sentiment_model = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english"
)
debug("✅ Model loaded successfully.")

# ---------- STEP 3: Classify sentiment ----------
def classify_sentiment(df):
    sentiments = []
    for text in df["Review_Text"]:
        result = sentiment_model(text[:512])[0]  # BERT token limit
        label = result["label"]
        sentiments.append("+ve" if label == "POSITIVE" else "-ve")
    df["Sentiment"] = sentiments
    return df

# ---------- STEP 4: Main ----------
def main():
    input_path = "Banking_App_Reviews_Full.docx"
    output_path = "banking_app_reviews_sentiment.csv"

    debug("📂 Extracting reviews with metadata...")
    df = extract_reviews_with_metadata(input_path)

    debug(f"🤖 Running sentiment analysis on {len(df)} reviews...")
    df = classify_sentiment(df)

    # ---------- STEP 5: Save to CSV ----------
    df.to_csv(output_path, index=False)
    print("✅ Sentiment analysis complete! Saved to:", output_path)
    debug(df.head(3))

if __name__ == "__main__":
    main()

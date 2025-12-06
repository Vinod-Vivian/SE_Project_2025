import docx
import pandas as pd
from transformers import pipeline
from util import debug   # ✅ Import global debug utilities

# ---------- STEP 1: Extract reviews and metadata ----------
def extract_reviews_with_metadata(docx_path):
    doc = docx.Document(docx_path)
    data = []
    uniq_ID = 0

    for para in doc.paragraphs:
        line = para.text.strip()
        # Expecting format: "ID | CommunicationEmail | Timestamp | Location | Review text | Mode | ResolveStatus | ClosedBy"
        if "|" in line and any(city in line for city in ["Bombay", "Madras", "Bangalore", "Delhi"]):
            parts = [p.strip() for p in line.split("|")]
            if len(parts) == 4:
                timestamp, location, review_text, mode = parts
                id = "T" + str(uniq_ID)
                comm_email = f"user_{id}@email.com"
                data.append((id, comm_email, timestamp, location, review_text, mode, False, "Unresolved"))
                uniq_ID += 1
    return pd.DataFrame(data, columns=["TicketID", "CommunicationEmail", "Timestamp", "Location", "Review_Text", "Mode_Review", "ResolveStatus", "ClosedBy"])

# ---------- STEP 2: Load IMPROVED sentiment model ----------
debug("⚙️ Loading sentiment model (Roberta for Reviews)...")

# We use a model better suited for public comments/reviews than the previous movie-review model
sentiment_model = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment",
    tokenizer="cardiffnlp/twitter-roberta-base-sentiment"
)
debug("✅ Model loaded successfully.")

# ---------- STEP 3: Classify sentiment ----------
def classify_sentiment(df):
    sentiments = []
    
    # ✅ UPDATED MAPPING: Merging Neutral into Negative
    # LABEL_0 = Negative -> "-ve"
    # LABEL_1 = Neutral  -> "-ve" (Treating Neutral as Negative)
    # LABEL_2 = Positive -> "+ve"
    
    label_map = {
        "LABEL_0": "-ve",
        "LABEL_1": "-ve",  # <--- This is the key change
        "LABEL_2": "+ve"
    }
    
    for text in df["Review_Text"]:
        try:
            # truncation=True handles the 512 limit safely
            result = sentiment_model(text, truncation=True, max_length=512)[0]
            
            raw_label = result["label"]
            
            # Map the model's label to your format
            mapped_sentiment = label_map.get(raw_label, "-ve") # Default to -ve if unsure
            sentiments.append(mapped_sentiment)
            
        except Exception as e:
            debug(f"⚠️ Error analyzing review: {e}")
            # If error, treat as negative (safe fail)
            sentiments.append("-ve")
            
    df["Sentiment"] = sentiments
    return df

# ---------- STEP 4: Main ----------
def main():
    input_path = "Banking_App_Reviews_Full.docx"
    output_path = "banking_app_reviews_sentiment.csv"

    debug("📂 Extracting reviews with metadata...")
    try:
        df = extract_reviews_with_metadata(input_path)
    except Exception as e:
        debug(f"❌ Error reading DOCX file: {e}")
        return

    debug(f"🤖 Running sentiment analysis on {len(df)} reviews...")
    df = classify_sentiment(df)

    # ---------- STEP 5: Save to CSV ----------
    df.to_csv(output_path, index=False)
    print("✅ Sentiment analysis complete! Saved to:", output_path)
    debug(df.head(3))

if __name__ == "__main__":
    main()

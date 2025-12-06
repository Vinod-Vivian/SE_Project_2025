import pandas as pd
import json
import os
from sklearn.cluster import AgglomerativeClustering
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
from flask import jsonify, has_app_context
from util import debug  

# Global model cache to prevent reloading (Speed optimization)
embedding_model = None
kw_model = None

def analyze_emergency_issues(data_path="banking_app_reviews_sentiment.csv"):
    global embedding_model, kw_model

    debug("📉 Starting Emergency Issue Analysis (Clustering)...")

    # ---------- STEP 1: Load Data ----------
    if not os.path.exists(data_path):
        debug(f"⚠️ Data file {data_path} not found. Returning empty list.")
        return []

    df = pd.read_csv(data_path)
    
    # Normalize column names just in case
    df.columns = [c.strip() for c in df.columns]
    
    # Filter for NEGATIVE reviews only
    # We accept "-ve", "negative", or "Negative"
    df_neg = df[df["Sentiment"].astype(str).str.lower().str.contains("negative|-ve")].copy()
    texts = df_neg["Review_Text"].tolist()

    debug(f"📊 Analyzing {len(texts)} negative reviews...")

    if len(texts) < 3:
        debug("⚠️ Not enough data to cluster (need at least 3).")
        return []

    # ---------- STEP 2: Load Models (Lazy Loading) ----------
    if embedding_model is None:
        debug("⚙️ Loading Embedding Model (MiniLM)...")
        embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    
    if kw_model is None:
        debug("⚙️ Loading Keyword Model (KeyBERT)...")
        kw_model = KeyBERT(model=embedding_model)

    # ---------- STEP 3: Embed & Cluster ----------
    # Convert text to numbers
    embeddings = embedding_model.encode(texts, show_progress_bar=False)

    # Calculate similarity
    similarity_matrix = cosine_similarity(embeddings)
    distance_matrix = 1 - similarity_matrix

    # Cluster (Group similar items)
    clustering = AgglomerativeClustering(
        n_clusters=None,
        metric="precomputed", 
        linkage="average",
        distance_threshold=0.45 # Adjust this: Lower = stricter groups, Higher = broader groups
    )
    cluster_labels = clustering.fit_predict(distance_matrix)
    df_neg["Cluster"] = cluster_labels

    # ---------- STEP 4: Generate Labels & Summaries ----------
    # Group text by cluster ID
    cluster_texts = df_neg.groupby("Cluster")["Review_Text"].apply(lambda x: " ".join(x)).to_dict()
    
    top_issues_list = []
    
    # Analyze each cluster
    counts = df_neg["Cluster"].value_counts()
    
    debug("🔍 Generating Cluster Labels...")
    for cluster_id, count in counts.items():
        if count < 2: continue # Ignore single outliers
        
        full_text = cluster_texts[cluster_id]
        
        # Extract keywords to name the cluster (e.g., "login otp failure")
        keywords = kw_model.extract_keywords(
            full_text, 
            keyphrase_ngram_range=(1, 2), 
            stop_words="english", 
            top_n=2
        )
        
        # Create a readable label
        if keywords:
            label = " / ".join([kw[0] for kw in keywords]).title()
        else:
            label = f"Issue Type {cluster_id}"

        # Get example reviews
        examples = df_neg[df_neg["Cluster"] == cluster_id]["Review_Text"].head(3).tolist()

        top_issues_list.append({
            "Category": label,
            "Count": int(count),
            "Examples": examples
        })

    # Sort by count (biggest problems first)
    top_issues_list = sorted(top_issues_list, key=lambda x: x["Count"], reverse=True)

    # ---------- STEP 5: Save JSON (Crucial for Page 4) ----------
    output_json = "top_emergency_issues.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(top_issues_list, f, indent=4, ensure_ascii=False)
    
    debug(f"✅ Emergency issues saved to: {output_json}")

    # Return Flask JSON if in app context
    if has_app_context():
        return jsonify(top_issues_list)
    return top_issues_list

# Self-Test
if __name__ == "__main__":
    analyze_emergency_issues()
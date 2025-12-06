from sys import stdout
import pandas as pd
import json
from sklearn.cluster import AgglomerativeClustering
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
from transformers import pipeline
from flask import jsonify, has_app_context
from util import debug

# Global Cache for Models
bart_classifier = None

# ---------- PART 1: THE NEW ROUTING SYSTEM (Feature 1) ----------
def generate_routing_stats(data_path="banking_app_reviews_sentiment.csv"):
    global bart_classifier
    
    debug("🚦 Starting Feedback Routing Engine (Batch Mode)...")
    
    # 1. Load Data
    try:
        df = pd.read_csv(data_path)
    except:
        return {"error": "CSV not found"}

    # 2. Load AI Model (DistilBART for speed)
    if bart_classifier is None:
        debug("⚙️ Loading Routing Model (DistilBART)...")
        bart_classifier = pipeline(
            "zero-shot-classification", 
            model="valhalla/distilbart-mnli-12-3"
        )

    DEPARTMENTS = [
        "IT Support (Crashes/Bugs)", "Loans Dept (Rates/EMI)", 
        "Customer Service (Staff/Chat)", "Payments & UPI (Failed Txns)",
        "Security (Fraud/Login)", "Marketing (Rewards/UI)"
    ]
    INTENTS = ["Complaint", "Query", "Suggestion", "Appreciation"]

    # 3. PREPARE BATCH DATA
    # We take ALL reviews (no .head() limit)
    # Filter out empty strings to prevent errors
    df = df.dropna(subset=["Review_Text"])
    all_texts = df["Review_Text"].tolist()
    
    debug(f"🔄 Processing {len(all_texts)} reviews in BATCHES (Much Faster)...")

    # 4. RUN BATCH INFERENCE
    # Instead of a for loop, we pass the whole list!
    # batch_size=8 is good for CPU.
    
    routed_data = []
    dept_counts = {d: 0 for d in DEPARTMENTS}

    # Run Department Classification (Batch)
    debug("   ╰─ Classifying Departments...")
    dept_results = bart_classifier(all_texts, DEPARTMENTS, multi_label=False, batch_size=8)
    
    # Run Intent Classification (Batch)
    debug("   ╰─ Classifying Intents...")
    intent_results = bart_classifier(all_texts, INTENTS, multi_label=False, batch_size=8)

    # 5. MERGE RESULTS
    debug("   ╰─ Aggregating results...")
    for i, text in enumerate(all_texts):
        top_dept = dept_results[i]["labels"][0]
        top_intent = intent_results[i]["labels"][0]
        
        dept_counts[top_dept] += 1
        
        # Only keep 20 recent examples for JSON size
        if i < 20:
            routed_data.append({
                "Review": text[:100] + "...",
                "Department": top_dept,
                "Intent": top_intent
            })

    result = {
        "Department_Distribution": dept_counts,
        "Recent_Routed_Tickets": routed_data
    }

    debug("✅ Routing Complete.")
    
    if has_app_context():
        return jsonify(result)
    return result


# ---------- PART 2: THE EXISTING CLUSTERING (Branch/Mode) ----------
# (I kept your original code here so you don't lose it)

def analyze_branch_mode(branch: str, mode: str):
    df = pd.read_csv("banking_app_reviews_sentiment.csv")
    try:
        branch = branch.strip().title()
        mode = mode.strip().lower()

        df_filtered = df[
            (df["Location"].str.title() == branch)
            & (df["Mode_Review"].str.lower() == mode)
            & (df["Sentiment"] == "-ve")
        ].copy()

        if df_filtered.empty:
            result = {"message": f"No negative reviews for {branch} ({mode})", "data": []}
            return jsonify(result) if has_app_context() else result

        texts = df_filtered["Review_Text"].tolist()
        
        # Clustering Logic (Same as before)
        model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode(texts, show_progress_bar=False)
        clustering = AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average", distance_threshold=0.35)
        cluster_labels = clustering.fit_predict(1 - cosine_similarity(embeddings))
        df_filtered["Cluster"] = cluster_labels
        
        # Summaries
        kw_model = KeyBERT(model="all-MiniLM-L6-v2")
        cluster_texts = df_filtered.groupby("Cluster")["Review_Text"].apply(lambda x: " ".join(x)).to_dict()
        
        output = []
        counts = df_filtered["Cluster"].value_counts().reset_index()
        counts.columns = ["Cluster", "Count"]

        for _, row in counts.iterrows():
            cluster_id = row.Cluster
            text = cluster_texts[cluster_id]
            keywords = kw_model.extract_keywords(text, keyphrase_ngram_range=(1, 2), top_n=2)
            label = " / ".join([kw[0] for kw in keywords]).title() if keywords else f"Issue {cluster_id}"
            examples = df_filtered[df_filtered["Cluster"] == cluster_id]["Review_Text"].head(2).tolist()
            
            output.append({"Category": label, "Count": int(row.Count), "Examples": examples})

        return jsonify(output) if has_app_context() else output

    except Exception as e:
        return jsonify({"error": str(e)}) if has_app_context() else {"error": str(e)}

if __name__ == "__main__":
    # Test Routing
    print(json.dumps(generate_routing_stats(), indent=4))
    
import os
import sys
import json
from dotenv import load_dotenv
import requests
import pandas as pd
from flask import jsonify, has_app_context
from util import debug

load_dotenv()

# Global Cache for Models
bart_classifier = None

# ---------- PART 1: THE ROUTING SYSTEM ----
def summarize_feedback(feedback_list, dept_name, intent):

    GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemma-3-27b-it:generateContent"

    headers = {
        "x-goog-api-key": os.getenv("GEMINI_API_KEY"),
        "Content-Type": "application/json"
    }

    text_block = "\n".join(f"- {item}" for item in feedback_list)

    prompt = (
        "Summarize the following bank customer feedbacks."
        f"They are of concern to the department: {dept_name} and have the intent: {intent}"
        "Identify common themes and recommended actions(if any)."
        "Keep output limited to 100 words (150 words max.).\n\n"
        f"{text_block}"
    )

    payload = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }

    response = requests.post(GEMINI_URL, headers=headers, json=payload)
    response.raise_for_status()

    data = response.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except:
        sys.exit(1)

def generate_feedback_summaries(feedback_data):
    # Create dictionary
    feedback_dictionary= {}
    for fb in feedback_data:
        dept = fb["Department"]
        intent = fb["Intent"]
        tid = fb["TID"]
        review = fb["Review"]

        if dept not in feedback_dictionary:
            feedback_dictionary[dept] = {}
        
        if intent not in feedback_dictionary[dept]:
            feedback_dictionary[dept][intent] = {
                "TID": [],
                "reviews": [],
                "summary": None
            }
        
        feedback_dictionary[dept][intent]["TID"].append(tid)
        feedback_dictionary[dept][intent]["reviews"].append(review)
    
    print("Generating feedback summaries...")
    for dept, intents in feedback_dictionary.items():
        for intent, intent_data in intents.items():

            feedbacks = intent_data["reviews"]

            if feedbacks:
                summary = summarize_feedback(
                    feedback_list=feedbacks,
                    dept_name=dept,
                    intent=intent
                )

                feedback_dictionary[dept][intent]["summary"] = summary
    
    return feedback_dictionary


def generate_routing_stats(data_path="banking_app_reviews_sentiment.csv"):    

    if os.path.exists("./feedback_summaries.json"):
        with open("feedback_summaries.json", "r", encoding="utf-8") as f:
            result = json.load(f)
        if has_app_context():
            return jsonify(result)
        return result

    global bart_classifier
    
    # ✅ LAZY IMPORT: Only load these heavy libraries when this function actually runs
    from transformers import pipeline 
    
    debug("🚦 Starting Feedback Routing Engine (Batch Mode)...")
    
    # 1. Load Data
    try:
        df = pd.read_csv(data_path)
        df = df[df["ResolveStatus"] == False]
    except:
        return {"error": "CSV not found"}

    # 2. Load AI Model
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
    df = df.dropna(subset=["Review_Text"])
    all_texts = df["Review_Text"].tolist()
    
    debug(f"🔄 Processing {len(all_texts)} reviews in BATCHES...")

    routed_data = []
    dept_counts = {d: 0 for d in DEPARTMENTS}

    # 4. RUN BATCH INFERENCE
    dept_results = bart_classifier(all_texts, DEPARTMENTS, multi_label=False, batch_size=8)
    intent_results = bart_classifier(all_texts, INTENTS, multi_label=False, batch_size=8)

    # 5. MERGE RESULTS
    for i, text in enumerate(all_texts):
        top_dept = dept_results[i]["labels"][0]
        top_intent = intent_results[i]["labels"][0]
        
        dept_counts[top_dept] += 1
        
        routed_data.append({
            "TID": df["TicketID"].iloc[i],
            "Review": text,
            "Department": top_dept,
            "Intent": top_intent
        })

    if os.path.exists("./feedback_summaries.json"):
        with open("feedback_summaries.json", "r", encoding="utf-8") as f:
            feedback_summaries = json.load(f)
    else:
        feedback_summaries = generate_feedback_summaries(routed_data)

    result = {
        "Department_Distribution": dept_counts,
        "Tickets_to_be_routed": routed_data,
        "Feedback_Summaries": feedback_summaries
    }    

    debug("✅ Routing Complete.")

    with open("feedback_summaries.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4, ensure_ascii=False)
    
    if has_app_context():
        return jsonify(result)
    return result


# ---------- PART 2: THE CLUSTERING SYSTEM ----------
def analyze_branch_mode(branch: str, mode: str):
    # ✅ LAZY IMPORT: Move these heavy imports inside here too
    from sklearn.cluster import AgglomerativeClustering
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
    from keybert import KeyBERT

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
        
        # Clustering Logic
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
    print(json.dumps(generate_routing_stats(), indent=4))
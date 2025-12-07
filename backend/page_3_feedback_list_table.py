import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
from tabulate import tabulate
from flask import jsonify, has_app_context
import json
from util import debug  


def generate_feedback_table(data_path="banking_app_reviews_sentiment.csv"):
    # ---------- STEP 1: Load full feedback ----------
    df = pd.read_csv(data_path)
    texts = df["Review_Text"].astype(str).tolist()
    debug(f"🧾 Loaded {len(texts)} total reviews (positive + negative).")

    if not texts:
        return jsonify([]) if has_app_context() else []

    # ---------- STEP 2: Generate embeddings ----------
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(texts, show_progress_bar=True)

    # ---------- STEP 3: Cluster semantically similar reviews ----------
    similarity_matrix = cosine_similarity(embeddings)
    distance_matrix = 1 - similarity_matrix

    clustering = AgglomerativeClustering(
        n_clusters=None,
        metric="precomputed",
        linkage="average",
        distance_threshold=0.35
    )

    cluster_labels = clustering.fit_predict(distance_matrix)
    df["Cluster"] = cluster_labels

    # ---------- STEP 4: Derive descriptive labels per cluster ----------
    kw_model = KeyBERT(model="all-MiniLM-L6-v2")
    cluster_texts = df.groupby("Cluster")["Review_Text"].apply(lambda x: " ".join(x)).to_dict()

    cluster_labels_dict = {}
    for cluster_id, text in cluster_texts.items():
        keywords = kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 2),
            stop_words="english",
            top_n=3
        )
        label = " / ".join([kw for kw, _ in keywords]) if keywords else f"Issue_{cluster_id}"
        cluster_labels_dict[cluster_id] = label.title()

    df["Category"] = df["Cluster"].map(cluster_labels_dict)

    # ---------- STEP 5: Tabulate all reviews ----------
    table_df = df.copy()
    # table_df["Review_Text"] = table_df["Review_Text"].apply(lambda x: x[:120] + "..." if len(x) > 120 else x)

    debug("\n📊 Complete Feedback Table (All Sentiments):\n")
    debug(tabulate(table_df, headers="keys", tablefmt="grid", showindex=False))

    # ---------- STEP 6: Save to JSON ----------
    records = table_df.to_dict(orient="records")
    json_output_path = "feedback_issues_full.json"
    with open(json_output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=4, ensure_ascii=False)

    print(f"\n✅ Saved all feedback (clustered & labeled) to: {json_output_path}")
    print(json.dumps(records, indent=4, ensure_ascii=False))

    # Return Flask JSON if inside context, else plain list
    if has_app_context():
        return jsonify(records)
    return records


if __name__ == "__main__":
    result = generate_feedback_table()
    

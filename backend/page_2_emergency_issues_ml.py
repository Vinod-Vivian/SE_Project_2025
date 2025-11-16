from sys import stdout
import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
import json
from flask import jsonify, has_app_context
from util import debug 


def analyze_emergency_issues(data_path="banking_app_reviews_sentiment.csv"):
    # ---------- STEP 1: Load data ----------
    df = pd.read_csv(data_path)
    df_neg = df[df["Sentiment"] == "-ve"].copy()
    texts = df_neg["Review_Text"].tolist()

    debug(f"📉 Found {len(texts)} negative reviews to analyze.")
    if not texts:
        return jsonify([])

    # ---------- STEP 2: Encode reviews ----------
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(texts, show_progress_bar=True)

    # ---------- STEP 3: Cluster similar issues ----------
    similarity_matrix = cosine_similarity(embeddings)
    distance_matrix = 1 - similarity_matrix

    clustering = AgglomerativeClustering(
        n_clusters=None,
        metric="precomputed",  # ✅ updated
        linkage="average",
        distance_threshold=0.35
    )

    cluster_labels = clustering.fit_predict(distance_matrix)
    df_neg["Cluster"] = cluster_labels

    # ---------- STEP 4: Generate cluster summaries ----------
    kw_model = KeyBERT(model="all-MiniLM-L6-v2")
    cluster_texts = df_neg.groupby("Cluster")["Review_Text"].apply(lambda x: " ".join(x)).to_dict()

    cluster_labels_map = {}
    for cluster_id, text in cluster_texts.items():
        keywords = kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 2),
            stop_words="english",
            top_n=3
        )
        label = " / ".join([kw for kw, _ in keywords]) if keywords else f"Issue_{cluster_id}"
        cluster_labels_map[cluster_id] = label.title()

    counts = df_neg["Cluster"].value_counts().reset_index()
    counts.columns = ["Cluster", "Count"]

    issue_summary = (
        df_neg.groupby("Cluster")["Review_Text"]
        .apply(lambda x: " | ".join(x.head(2)))
        .reset_index()
    )

    top_clusters = counts.merge(issue_summary, on="Cluster")

    # ---------- STEP 5: Prepare output ----------
    top_issues_list = []
    debug("\n🚨 Top 3 Emergency Issue Categories (with auto-labels):")

    for _, row in top_clusters.iterrows():
        label = cluster_labels_map.get(row.Cluster, f"Issue_{row.Cluster}")
        debug(f"\n⚠️  {label}  |  {row.Count} similar complaints")
        examples = row.Review_Text.split(" | ")
        for e in examples:
            debug("     -", e[:150], "...")

        top_issues_list.append({
            "Category": label,
            "Count": int(row.Count),
            "Examples": [e.strip() for e in examples if e.strip()]
        })

    # ---------- STEP 6: Save to JSON ----------
    output_json = "top_emergency_issues.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(top_issues_list, f, indent=4, ensure_ascii=False)
        json.dump(top_issues_list, stdout, indent=4, ensure_ascii=False)

    debug(f"\n✅ JSON output saved to: {output_json}")
    # Return Flask JSON only if in app context, otherwise return plain list
    if has_app_context():
        return jsonify(top_issues_list)
    return top_issues_list


if __name__ == "__main__":
    result = analyze_emergency_issues()
    # result may be a Flask Response if called under app_context; handle both cases
    if hasattr(result, "get_json"):  # Flask Response
        printed = result.get_json()
    else:
        printed = result
    print("\n\n Top emergency issues are: \n\n " + json.dumps(printed, indent=4, ensure_ascii=False))


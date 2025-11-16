from sys import stdout
import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
import json
from flask import jsonify, has_app_context
from util import debug

# ---------- STEP 1: Load sentiment data ----------
df = pd.read_csv("banking_app_reviews_sentiment.csv")

# ---------- STEP 2: Filter by branch + mode ----------
def analyze_branch_mode(branch: str, mode: str):
    try:
        branch = branch.strip().title()
        mode = mode.strip().lower()

        df_filtered = df[
            (df["Location"].str.title() == branch)
            & (df["Mode_Review"].str.lower() == mode)
            & (df["Sentiment"] == "-ve")
        ].copy()

        if df_filtered.empty:
            msg = f"⚠️ No negative reviews found for branch '{branch}' and mode '{mode}'."
            debug(msg)
            result = {"message": msg, "data": []}
            return jsonify(result) if has_app_context() else result

        texts = df_filtered["Review_Text"].tolist()
        debug(f"\n📉 Found {len(texts)} negative reviews for {branch} ({mode}).")

        # ---------- STEP 3: Encode reviews ----------
        model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = model.encode(texts, show_progress_bar=False)

        # ---------- STEP 4: Cluster based on semantic similarity ----------
        similarity_matrix = cosine_similarity(embeddings)
        distance_matrix = 1 - similarity_matrix

        clustering = AgglomerativeClustering(
            n_clusters=None,
            metric="precomputed",
            linkage="average",
            distance_threshold=0.35
        )

        cluster_labels = clustering.fit_predict(distance_matrix)
        df_filtered["Cluster"] = cluster_labels

        # ---------- STEP 5: Extract cluster summaries ----------
        kw_model = KeyBERT(model="all-MiniLM-L6-v2")
        cluster_texts = df_filtered.groupby("Cluster")["Review_Text"].apply(lambda x: " ".join(x)).to_dict()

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

        # ---------- STEP 6: Summarize counts + examples ----------
        counts = df_filtered["Cluster"].value_counts().reset_index()
        counts.columns = ["Cluster", "Count"]

        issue_summary = (
            df_filtered.groupby("Cluster")["Review_Text"]
            .apply(lambda x: list(x.head(2)))  # top 2 examples
            .reset_index()
        )

        issues = counts.merge(issue_summary, on="Cluster").sort_values(by="Count", ascending=False)

        # ---------- STEP 7: debug + JSON output ----------
        output = []
        debug(f"\n🚨 Negative Issue Categories for {branch} ({mode}):")
        debug("───────────────────────────────────────────────")

        for _, row in issues.iterrows():
            label = cluster_labels_map.get(row.Cluster, f"Issue_{row.Cluster}")
            examples = [e.strip() for e in row.Review_Text if e.strip()]
            output.append({
                "Category": label,
                "Count": int(row.Count),
                "Examples": examples
            })

            debug(f"\n⚠️  {label}  |  {row.Count} similar complaints")
            for e in examples:
                debug("     -", e[:150], "...")

        # ---------- STEP 8: Save JSON ----------
        output_file = f"issues_{branch}_{mode}.json".replace(" ", "_")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=4, ensure_ascii=False)
            json.dump(output, stdout, indent=4, ensure_ascii=False)

        debug(f"\n✅ Results saved to: {output_file}")

        # Flask or CLI return
        return jsonify(output) if has_app_context() else output

    except Exception as e:
        error_response = {"error": str(e)}
        return jsonify(error_response) if has_app_context() else error_response


# ---------- STEP 9: Main ----------
if __name__ == "__main__":
    # branch = input("Enter branch (e.g., Delhi, Bombay, Bangalore, Madras): ").strip()
    # mode = input("Enter mode (branch/app): ").strip()
    branch = "Delhi"
    mode = "app"

    result = analyze_branch_mode(branch, mode)

    # Handle Flask vs CLI output
    if hasattr(result, "get_json"):
        result = result.get_json()

    debug("\n🧾 Final JSON Output:\n", json.dumps(result, indent=4, ensure_ascii=False))

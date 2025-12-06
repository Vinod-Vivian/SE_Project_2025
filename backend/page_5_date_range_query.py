import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from keybert import KeyBERT
import json
from flask import jsonify, has_app_context
from util import debug  

# ---------- STEP 1: Load dataset ON DEMAND ----------
def load_reviews_data():
    """Load CSV only when needed - safe for lazy import"""
    try:
        df = pd.read_csv("banking_app_reviews_sentiment.csv")
        df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
        df = df.dropna(subset=["Timestamp"])
        debug("✅ CSV loaded successfully for date range query")
        return df
    except FileNotFoundError:
        debug("❌ CSV file not found - sentiment analysis not run yet")
        return pd.DataFrame()  # Empty DF - safe fallback
    except Exception as e:
        debug(f"❌ Error loading CSV: {e}")
        return pd.DataFrame()


# ---------- STEP 2: Main Analysis Function ----------
def analyze_feedbacks(period: str, from_date: str, to_date: str):
    try:
        # ✅ LOAD DATA ON DEMAND (after sentiment script creates CSV)
        df = load_reviews_data()
        if df.empty:
            result = {"message": "No data available. Run sentiment analysis first."}
            return jsonify(result) if has_app_context() else result
        
        start = pd.to_datetime(from_date)
        end = pd.to_datetime(to_date)
        df_range = df[(df["Timestamp"] >= start) & (df["Timestamp"] <= end)].copy()

        if df_range.empty:
            debug("⚠️ No feedback found in this date range.")
            result = {"message": "No feedback found in this date range."}
            return jsonify(result) if has_app_context() else result

        # ---------- 1️⃣ Volume ----------
        volume = len(df_range)

        # ---------- 2️⃣ Top 3 Trending Issues (Clustering + KeyBERT) ----------
        df_neg = df_range[df_range["Sentiment"] == "-ve"].copy()
        texts = df_neg["Review_Text"].tolist()

        top_trending = []
        if len(texts) > 0:
            model = SentenceTransformer("all-MiniLM-L6-v2")
            embeddings = model.encode(texts, show_progress_bar=False)

            similarity_matrix = cosine_similarity(embeddings)
            distance_matrix = 1 - similarity_matrix

            clustering = AgglomerativeClustering(
                n_clusters=None,
                metric="precomputed",
                linkage="average",
                distance_threshold=0.35
            )

            cluster_labels = clustering.fit_predict(distance_matrix)
            df_neg["Cluster"] = cluster_labels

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
                .apply(lambda x: list(x.head(2)))  # 2 examples per cluster
                .reset_index()
            )

            top_clusters = counts.head(3).merge(issue_summary, on="Cluster")

            for _, row in top_clusters.iterrows():
                label = cluster_labels_map.get(row.Cluster, f"Issue_{row.Cluster}")
                examples = [e.strip() for e in row.Review_Text if e.strip()]
                top_trending.append({
                    "Category": label,
                    "Count": int(row.Count),
                    "Reviews": examples
                })

        # ---------- 3️⃣ Sentiment Trend (week/month/year) ----------
        freq_map = {"week": "W", "month": "M", "year": "Y"}
        freq = freq_map.get(period)
        if not freq:
            raise ValueError("Invalid period type. Must be one of: week, month, year")

        df_trend = (
            df_range.groupby([pd.Grouper(key="Timestamp", freq=freq), "Sentiment"])
            .size()
            .reset_index(name="Count")
        )
        df_trend["Timestamp"] = df_trend["Timestamp"].dt.strftime("%Y-%m-%d")

        df_pivot = df_trend.pivot(index="Timestamp", columns="Sentiment", values="Count").fillna(0).reset_index()

        # ---------- 4️⃣ Most Active Branches ----------
        active_branches = df_range["Location"].value_counts().head(3).to_dict()

        # ---------- 5️⃣ Most Active Products ----------
        active_products = df_range["Mode_Review"].value_counts().head(2).to_dict()

        # ---------- Combine all results ----------
        results = {
            "Period_Type": period,
            "Date_Range": {"From": from_date, "To": to_date},
            "Volume": volume,
            "Top_Trending_Issues": top_trending,
            "Sentiment_Trend": df_pivot.to_dict(orient="records"),
            "Most_Active_Branches": active_branches,
            "Most_Active_Products": active_products
        }

        # ---------- Debug summary ----------
        debug("\n📊 Feedback Analytics Summary")
        debug("─────────────────────────────")
        debug(f"🗓 Date Range: {from_date} → {to_date}")
        debug(f"📈 Period Type: {period}")
        debug(f"💬 Volume: {volume}")

        debug("\n🔥 Top 3 Trending Issues:")
        for issue in top_trending:
            debug(f"⚠️  {issue['Category']}  |  {issue['Count']} similar complaints")
            for e in issue["Reviews"]:
                debug("     -", e[:150], "...")

        debug("\n🏦 Most Active Branches:", active_branches)
        debug("📱 Most Active Products:", active_products)
        debug("\n📉 Sentiment Trend (for graph):")
        debug(df_pivot)

        # ---------- Save JSON ----------
        output_json = "temporal_feedback_summary.json"
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4, ensure_ascii=False)

        debug(f"\n✅ Analytics JSON saved to: {output_json}")


        print("\n\n 🧾 Date_Query JSON Output:\n",json.dumps(results, indent=4, ensure_ascii=False))

        return jsonify(results) if has_app_context() else results

    except Exception as e:
        error_response = {"error": str(e)}
        return jsonify(error_response) if has_app_context() else error_response


# ---------- STEP 3: Main ----------
if __name__ == "__main__":
    period = 'week'
    from_date = '2025-07-01'
    to_date = '2025-10-31'

    result = analyze_feedbacks(period, from_date, to_date)

    # if returned as Flask response
    if hasattr(result, "get_json"):
        result = result.get_json()

    debug("\n🧾 Final JSON Output:\n", json.dumps(result, indent=4, ensure_ascii=False))

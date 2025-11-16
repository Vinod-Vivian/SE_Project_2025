import pandas as pd
import re
import json
from flask import jsonify, has_app_context
from util import debug 


def calculate_customer_metrics():
    # ---------- STEP 1: Load data ----------
    df = pd.read_csv("banking_app_reviews_sentiment.csv")
    df["Sentiment"] = df["Sentiment"].str.strip().str.lower()
    total = len(df)

    # ---------- STEP 2: Keyword groups ----------
    service_keywords = ["customer", "support", "service", "staff", "help", "call", "chat"]
    app_keywords = ["app", "mobile", "upi", "login", "transaction", "update", "feature"]
    effort_keywords = ["hard", "difficult", "confusing", "slow", "complex", "many steps", "effort"]
    churn_keywords = ["stopped", "quit", "uninstall", "delete", "no longer", "switch", "moved"]
    promoter_keywords = ["love", "recommend", "great", "awesome", "best", "fantastic", "amazing", "satisfied"]
    detractor_keywords = ["hate", "bad", "worst", "terrible", "never", "disappointed", "poor"]

    def contains_keywords(text, keywords):
        text = str(text).lower()
        return any(re.search(rf"\b{kw}\b", text) for kw in keywords)

    # ---------- STEP 3: Flag categories ----------
    df["is_service_related"] = df["Review_Text"].apply(lambda x: contains_keywords(x, service_keywords))
    df["is_app_related"] = df["Review_Text"].apply(lambda x: contains_keywords(x, app_keywords))
    df["is_effort_related"] = df["Review_Text"].apply(lambda x: contains_keywords(x, effort_keywords))
    df["is_churn_related"] = df["Review_Text"].apply(lambda x: contains_keywords(x, churn_keywords))
    df["is_promoter"] = df["Review_Text"].apply(lambda x: contains_keywords(x, promoter_keywords))
    df["is_detractor"] = df["Review_Text"].apply(lambda x: contains_keywords(x, detractor_keywords))

    # ---------- STEP 4: Base sentiment counts ----------
    positive = len(df[df["Sentiment"].isin(["+ve", "positive"])])
    negative = len(df[df["Sentiment"].isin(["-ve", "negative"])])
    neutral = total - (positive + negative)

    # ---------- STEP 5: Derived metrics ----------
    # CSAT - overall positive %
    csat = round((positive / total) * 100, 2) if total > 0 else 0

    # CSS - service-related satisfaction
    service_feedback = df[df["is_service_related"]]
    css = round((len(service_feedback[service_feedback["Sentiment"].isin(["+ve", "positive"])]) / len(service_feedback) * 100), 2) if len(service_feedback) > 0 else 0

    # MAR - mobile app satisfaction
    app_feedback = df[df["is_app_related"]]
    mar = round((len(app_feedback[app_feedback["Sentiment"].isin(["+ve", "positive"])]) / len(app_feedback) * 100), 2) if len(app_feedback) > 0 else 0

    # CES - effort (inverted negative effort mentions)
    effort_feedback = df[df["is_effort_related"]]
    if len(effort_feedback) > 0:
        neg_effort = len(effort_feedback[effort_feedback["Sentiment"].isin(["-ve", "negative"])])
        ces = round((1 - (neg_effort / len(effort_feedback))) * 100, 2)
    else:
        ces = csat

    # CCR - churn %
    churn_feedback = df[df["is_churn_related"]]
    ccr = round((len(churn_feedback) / total) * 100, 2)

    # NPS - Net Promoter Score
    promoters = len(df[(df["Sentiment"].isin(["+ve", "positive"])) | (df["is_promoter"])])
    detractors = len(df[(df["Sentiment"].isin(["-ve", "negative"])) | (df["is_detractor"])])
    promoter_pct = (promoters / total) * 100
    detractor_pct = (detractors / total) * 100
    nps = round(promoter_pct - detractor_pct, 2)

    # ---------- STEP 6: Final metrics dictionary ----------
    metrics = {
        "Total_Reviews": total,
        "Positive_Reviews": positive,
        "Negative_Reviews": negative,
        "Metrics": {
            "Net_Promoter_Score_NPS": nps,
            "Customer_Satisfaction_Score_CSAT": csat,
            "Customer_Service_Satisfaction_CSS": css,
            "Mobile_App_Rating_MAR": mar,
            "Customer_Effort_Score_CES": ces,
            "Customer_Churn_Rate_CCR": ccr
        }
    }

    # ---------- STEP 7: Save JSON ----------
    output_json = "customer_metrics.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=4)

    print("✅ Metrics calculated successfully.\n")
    print(json.dumps(metrics, indent=4))

    # Return jsonify only if inside a Flask request context
    if has_app_context():
        return jsonify(metrics)
    else:
        return metrics


def main():
    # Run the calculation and print the metrics directly (for standalone run)
    df_result = calculate_customer_metrics()
    # jsonify returns a Response, so load from saved file for console print
    with open("customer_metrics.json", "r", encoding="utf-8") as f:
        debug("\n📊 Final Metrics JSON Output:\n", f.read())


if __name__ == "__main__":
    main()

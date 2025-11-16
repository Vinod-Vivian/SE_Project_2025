from sys import stdout
from transformers import pipeline
import re
import json
from flask import jsonify, has_app_context
from util import debug  

# ---------- STEP 1: Load pretrained models ----------
debug("🔍 Loading AI models... (this might take a few seconds on first run)")
sentiment_analyzer = pipeline("sentiment-analysis")
intent_classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli"
)

# ---------- STEP 2: Define action templates ----------
SOLUTION_TEMPLATES = {
    "login": "Advise IT/mobile app team to verify authentication services and communicate resolution to affected users promptly.",
    "upi": "Confirm UPI service availability with backend provider and ensure quick restoration; notify customers via in-app alert.",
    "transaction": "Cross-check payment gateway logs; if funds are stuck, initiate reversal and communicate timeline clearly to customer.",
    "crash": "Report to development QA for crash replication; release a hotfix update and inform users through app notifications.",
    "performance": "Suggest optimization of app performance, database tuning, and improved caching on mobile endpoints.",
    "customer service": "Train support staff on faster first-contact resolution and ensure SLAs are being met.",
    "loan": "Coordinate with lending operations to review loan module; ensure payment workflow is stable and clearly communicated.",
    "deposit": "Promote digital deposit journey; ensure documentation and status tracking are transparent in app.",
    "security": "Re-audit authentication mechanisms; enhance OTP reliability and alert customers of safe banking practices.",
    "refund": "Ensure transaction monitoring system flags failed payments for automatic refund within SLA timelines.",
    "staff": "Escalate to branch operations manager for staff behavior review; initiate service quality retraining if needed.",
    "offer": "Coordinate with marketing to validate offer configurations; ensure customer eligibility communicated clearly.",
    "notification": "Review notification delay issue; verify real-time push and SMS gateway reliability.",
    "language": "Implement multilingual QA testing; ensure language preferences persist across app sessions.",
    "password": "Advise secure but simplified credential reset flow; reduce repetitive PIN reset prompts.",
}

DEFAULT_SOLUTION = (
    "Acknowledge feedback, categorize issue appropriately, and ensure follow-up action "
    "through the respective banking operations or IT team."
)

# ---------- STEP 3: Define empathy templates ----------
EMPATHY_TEMPLATES = {
    "POSITIVE": [
        "Thank the customer for their positive feedback and highlight this to relevant teams.",
        "Encourage sharing positive experience testimonials to improve brand perception."
    ],
    "NEGATIVE": [
        "Acknowledge the inconvenience and ensure issue ownership until resolution.",
        "Follow up personally to regain customer trust and confirm issue closure."
    ],
    "NEUTRAL": [
        "Review the suggestion carefully; consider improvement opportunities if relevant."
    ]
}

# ---------- STEP 4: Function to classify & recommend ----------
def generate_review_recommendation(review_text: str):
    # --- Sentiment analysis ---
    sentiment_result = sentiment_analyzer(review_text)[0]
    sentiment_label = sentiment_result["label"]
    sentiment_score = sentiment_result["score"]
    sentiment = (
        "POSITIVE" if "POS" in sentiment_label.upper()
        else "NEGATIVE" if "NEG" in sentiment_label.upper()
        else "NEUTRAL"
    )

    # --- Intent classification ---
    candidate_intents = [
        "login issues", "UPI problems", "app crash", "slow performance",
        "customer service", "loan issue", "deposit", "refund", "security",
        "staff complaint", "offer/cashback", "notifications",
        "language problem", "password reset"
    ]
    intent_result = intent_classifier(review_text, candidate_intents)
    top_intent = intent_result["labels"][0]
    confidence = round(intent_result["scores"][0], 2)

    # --- Match to action template ---
    selected_solution = None
    for key, solution in SOLUTION_TEMPLATES.items():
        if re.search(key, top_intent.lower()):
            selected_solution = solution
            break
    if not selected_solution:
        selected_solution = DEFAULT_SOLUTION

    # --- Empathy message ---
    empathy_msg = EMPATHY_TEMPLATES.get(sentiment, [DEFAULT_SOLUTION])[0]

    # --- Build structured output ---
    result = {
        "Original_Review": review_text,
        "Detected_Sentiment": sentiment,
        "Detected_Intent": top_intent,
        "Intent_Confidence": confidence,
        "Empathy_Message": empathy_msg,
        "Recommended_Action": selected_solution
    }

    print("\n🧾 Review Analysis & Recommendation : \n ", json.dumps(result, indent=4, ensure_ascii=False))

    # Return Flask JSON if inside app context, else plain dict
    if has_app_context():
        return jsonify(result)
    return result


# ---------- STEP 5: Main driver ----------
if __name__ == "__main__":
    review = "App design looks okay but needs faster performance on older phones."
    result = generate_review_recommendation(review)

    debug("\n🧾 Review Analysis & Recommendation")
    debug("===================================")

    if hasattr(result, "get_json"):  # Flask Response
        result = result.get_json()

    debug(f"📌 Original Review:\n{result['Original_Review']}\n")
    debug(f"🧠 Sentiment: {result['Detected_Sentiment']} ({result['Intent_Confidence']*100:.1f}% confidence)")
    debug(f"🎯 Detected Intent: {result['Detected_Intent']}\n")
    debug(f"💬 Empathy Response:\n{result['Empathy_Message']}\n")
    debug(f"💡 Recommended Action:\n{result['Recommended_Action']}\n")

    # Save JSON output
    json_filename = "review_recommendation_output.json"
    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4)

    debug(f"✅ Full JSON saved to: {json_filename}")

import json
import sys
import os
import requests
from dotenv import load_dotenv
from transformers import pipeline
from flask import jsonify, has_app_context
from util import debug  

load_dotenv()

# ---------- STEP 1: Load The AI Models ----------
debug("🔍 Loading Classifier (The Brain)...")
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

debug("📝 Loading GenAI Polisher (The Artist)...")
generator = pipeline("text2text-generation", model="google/flan-t5-base") 

# ---------- STEP 2: The "Golden" Knowledge Base ----------
# These are the PERFECT facts. We will force the AI to use these.

NEGATIVE_MAP = {
    "ui/navigation issue": {
        "technical_action": "Review User Journey Map. Check for hidden menu items.",
        "email_fragment": "We appreciate your feedback on the layout. We are creating a quick guide to help you navigate the new design.",
        "required_data": "Please share a screenshot of the confusing screen via DM."
    },
    "double deduction": {
        "technical_action": "Check CBS logs for duplicate Transaction IDs. Initiate auto-reversal.",
        "email_fragment": "We will investigate the duplicate debit entry and process the reversal for the excess amount immediately.",
        "required_data": "Please share your Transaction ID via DM."
    },
    "upi failure": {
        "technical_action": "Check NPCI switch status. Trigger status query API.",
        "email_fragment": "We are tracking the status of your stuck UPI transaction and will update you on the refund shortly.",
        "required_data": "Please share your Transaction ID or UTR Number."
    },
    "login issues": {
        "technical_action": "Verify SMS Gateway latency. Check Spam filters.",
        "email_fragment": "We are troubleshooting the OTP delivery failure. A support agent will assist you with resetting your credentials.",
        "required_data": "Please DM us your Registered Mobile Number."
    },
    "app crash": {
        "technical_action": "Flag device model in Sentry logs.",
        "email_fragment": "We have passed your crash report to our technical team to include a fix in the next update.",
        "required_data": "Please let us know your Device Model and OS Version."
    },
    "poor support/chat": {
        "technical_action": "Escalate to Customer Experience Manager. Check Chatbot logs.",
        "email_fragment": "We sincerely apologize for the delay in our chat response. This is not the standard of service we aim for.",
        "required_data": "Please share your Ticket Number so we can prioritize this immediately."
    },
    "general inquiry": {
        "technical_action": "Escalate to General Support.",
        "email_fragment": "We are looking into your specific concern and have assigned a relationship manager to contact you.",
        "required_data": "Please share your Customer ID."
    }
}

POSITIVE_MAP = {
    "great ui/design": {
        "fragment": "We are thrilled that you are loving the new look!",
        "action": "Please rate us on the App Store."
    },
    "fast transaction/speed": {
        "fragment": "We are glad to hear your payments are flying through!",
        "action": "Try our new 'One-Tap Pay' widget."
    },
    "good rewards/cashback": {
        "fragment": "We are happy you enjoyed the rewards!",
        "action": "Check the 'Offers' tab every Friday for new deals."
    },
    "helpful support": {
        "fragment": "We will pass on your kind words to our support staff.",
        "action": "Feel free to reach out anytime."
    },
    "general praise": {
        "fragment": "Your encouragement motivates us every day.",
        "action": "Thank you for choosing us."
    }
}

EMERGENCY_FILE = "top_emergency_issues.json"

# ---------- STEP 3: The Logic ----------
def generate_review_recommendation(review_text: str, ticket_id: str):

    CACHE_FILE = "ai_insights.json"

    def load_cache():
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    
    def save_cache(cache):
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=4, ensure_ascii=False)
    
    cache = load_cache()

    if ticket_id in cache:
        print(f"Using cached insight for {ticket_id}")
        return cache[ticket_id]
    
    # PART A: Sentiment Check
    sentiment_labels = ["Customer Complaint", "Positive Feedback"]
    sentiment_result = classifier(review_text, sentiment_labels, multi_label=False)
    detected_type = sentiment_result["labels"][0]
    
    # Safety Net: Force complaint if negative words exist
    negative_triggers = ["lost", "deducted", "fail", "stuck", "error", "bug", "issue", "worst", "bad", "paid twice", "confusing", "chat"]
    if any(word in review_text.lower() for word in negative_triggers):
        detected_type = "Customer Complaint"

    # PART B: Context Retrieval (The "Manual" Logic)
    manual_draft = ""
    technical_action = ""
    top_intent = ""
    
    if detected_type == "Positive Feedback":
        pos_candidates = list(POSITIVE_MAP.keys())
        pos_result = classifier(review_text, pos_candidates, multi_label=False)
        top_intent = pos_result["labels"][0]
        
        data = POSITIVE_MAP.get(top_intent, POSITIVE_MAP["general praise"])
        # The Manual Draft
        manual_draft = f"Thank you! {data['fragment']} {data['action']}"
        technical_action = "Share feedback with Marketing Team."

    else:
        # Complaint Logic
        candidates = list(NEGATIVE_MAP.keys())
        if os.path.exists(EMERGENCY_FILE):
            try:
                with open(EMERGENCY_FILE, "r") as f:
                    for c in json.load(f): candidates.append(c["Category"])
            except: pass

        results = classifier(review_text, candidates, multi_label=False)
        top_intent = results["labels"][0]

        # Fix for your "Bills Paid" issue mapping to weird things
        if "bill" in top_intent.lower() or "paid" in top_intent.lower() or "twice" in top_intent.lower():
            top_intent = "double deduction"
        # Fix for "Chat" mapping to "OTP"
        if "chat" in review_text.lower() or "service" in review_text.lower():
            top_intent = "poor support/chat"

        if top_intent in NEGATIVE_MAP:
            data = NEGATIVE_MAP[top_intent]
            technical_action = data["technical_action"]
            # The Manual Draft (Contains the CRITICAL facts)
            manual_draft = f"We apologize for the {top_intent}. {data['email_fragment']} {data['required_data']}"
        else:
            manual_draft = f"We apologize for the issue with {top_intent}. We are looking into it. Please share your Customer ID."
            technical_action = "Escalate to Level 2 Support."

    # PART C: The GEN-AI "Polisher"
    # We feed the PERFECT MANUAL DRAFT to the AI and ask it to make it sound nice.
    # This prevents hallucinations because the source material is right there.

    # Generate RCA & Recommendation for query
    GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemma-3-27b-it:generateContent"

    headers = {
        "x-goog-api-key": os.getenv("GEMINI_API_KEY"),
        "Content-Type": "application/json"
    }

    text_block = review_text

    prompt = (
        "You are given a bank customer feedback/complaint."
        "Generate a simple Root-Cause analysis and recommend actions for the feedback(if any)."
        "The output should a plain text paragraph without any kind of markdown or formatting."
        "Keep output limited to 100 words.\n\n"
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
        technical_action = data["candidates"][0]["content"]["parts"][0]["text"]
    except:
        technical_action += " [Hybrid RCA generated]"
    
    prompt = (
        f"Rewrite this bank response to be professional, empathetic, and polite. "
        f"Do not remove the technical details: '{manual_draft}'"
    )

    # We lower temperature to 0.4 so it sticks closer to the script (less random)
    ai_response_list = generator(
        prompt, 
        max_length=128, 
        do_sample=True, 
        temperature=0.4, 
        repetition_penalty=1.2
    )
    
    generated_email = ai_response_list[0]['generated_text']

    # Final Polish
    final_email = f"Dear Customer,\n\n{generated_email}\n\nBest Regards,\nSupport Team"

    result = {
        "Original_Review": review_text,
        "Detected_Sentiment": detected_type,
        "Detected_Intent": top_intent if detected_type == "Customer Complaint" else "Appreciation",
        "Empathy_Message": final_email,
        "Recommended_Action": technical_action
    }

    # Memoize 
    cache[ticket_id] = result
    save_cache(cache)

    print("\n⚡ GenAI Response Generated:")
    print(json.dumps(result, indent=4))

    if has_app_context():
        return jsonify(result)
    return result

if __name__ == "__main__":
    # Test 1: Your Double Bill issue (Should now ask for Txn ID)
    generate_review_recommendation("Bills get paid twice sometimes. Lost money once because of duplicate processing.")
    
    # Test 2: UI (Should not hallucinate screenshots)
    generate_review_recommendation("The interface looks nice but is super confusing.")
    
    # Test 3: Chat (Should fix the OTP error)
    generate_review_recommendation("Customer service takes forever to respond in the chat.")
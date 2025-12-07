"""
Flask REST controller Optimized.
Fixes: Double Startup Loop & Background AI Loading.
"""

from flask import Flask, request, jsonify
from flask_mail import Mail, Message
from flask_cors import CORS
import jwt
import datetime
from werkzeug.security import check_password_hash, generate_password_hash
import os
import threading  # ✅ REQUIRED FOR BACKGROUND LOADING

# ---------- Import backend modules ----------
import page_0_sentiment_analysis_ml
import page_2_metrics_generator
import page_2_emergency_issues_ml
import page_2_sentiment_summary_table_to_json
import page_3_feedback_list_table
import page_4_recommender
import page_5_date_range_query
import page_6_action_center

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"])
app.config['SECRET_KEY'] = 'user_defined_flask_secret_key'

# ---------- MULTIPLE USERS WITH ROLE-BASED ACCESS ----------
admin_user = {
    'userIdentifier': 'admin@insightify.com',
    'password_hash': generate_password_hash('admin@123'),
    'role': 'admin'
}

analyst1_user = {
    'userIdentifier': 'analyst1@insightify.com',
    'password_hash': generate_password_hash('analyst@123'),
    'role': 'analyst'
}

analyst2_user = {
    'userIdentifier': 'analyst2@insightify.com',
    'password_hash': generate_password_hash('analyst@123'),
    'role': 'analyst'
}

# All users in one place for easy management
USERS = [admin_user, analyst1_user, analyst2_user]

# ---------- MailHog configuration ----------
app.config['MAIL_SERVER'] = 'localhost'
app.config['MAIL_PORT'] = 1025
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = "admin@insightify.com"
app.config['MAIL_PASSWORD'] = "admin@123"
app.config['MAIL_DEFAULT_SENDER'] = 'admin@insightify.com'

mail = Mail(app)

# ---------- GLOBAL CACHE ----------
APP_CACHE = {
    "metrics": None,
    "emergency_issues": None,
    "sentiment_pie": None,
    "feedback_table": None,
    "routing_stats": {"status": "calculating", "Department_Distribution": {}} # Default state
}

# ---------- BACKGROUND WORKER ----------
def run_heavy_ai_tasks():
    """
    Runs the slow AI tasks in the background so the server starts INSTANTLY.
    """
    print("\n🧵 BACKGROUND THREAD: Starting Heavy AI Analysis...")
    
    try:
        # A. Emergency Issues (Medium Speed)
        print("   [Background] Identifying Emergency Issues...")
        issues = page_2_emergency_issues_ml.analyze_emergency_issues()
        APP_CACHE["emergency_issues"] = issues.get_json() if hasattr(issues, 'get_json') else issues
        
        # B. Routing Engine (Slowest Part)
        print("   [Background] Auto-Routing 100+ Tickets...")
        routing_result = page_6_action_center.generate_routing_stats()
        
        if hasattr(routing_result, 'get_json'):
            routing_data = routing_result.get_json()
        else:
            routing_data = routing_result

        APP_CACHE["routing_stats"] = routing_data
        
        # Print Summary to Console
        if "Department_Distribution" in routing_data:
            print("\n   📊 ROUTING COMPLETE:")
            for dept, count in routing_data["Department_Distribution"].items():
                print(f"   {dept:<30} | {count}")
            print("\n")
        
    except Exception as e:
        print(f"❌ BACKGROUND ERROR: {e}")

# ---------- MAIN INITIALIZATION ----------
def initialize_fast_tasks():
    """
    Only runs the FAST tasks needed for immediate login.
    """
    print("------------------------------------------------")
    print("🚀 SYSTEM STARTUP: Loading Fast Modules...")
    
    try:
        # 1. Sentiment Engine (Fast load)
        page_0_sentiment_analysis_ml.main()
        
        # 2. Metrics (Fast Math)
        metrics = page_2_metrics_generator.calculate_customer_metrics()
        APP_CACHE["metrics"] = metrics.get_json() if hasattr(metrics, 'get_json') else metrics
        
        # 3. Pie Chart (Fast Count)
        pie = page_2_sentiment_summary_table_to_json.generate_sentiment_summary()
        APP_CACHE["sentiment_pie"] = pie.get_json() if hasattr(pie, 'get_json') else pie
        
        # 4. Feedback Table (Fast Read)
        table = page_3_feedback_list_table.generate_feedback_table()
        APP_CACHE["feedback_table"] = table.get_json() if hasattr(table, 'get_json') else table
        
        print("✅ FAST MODULES READY. Starting Background AI...")
        
        # START BACKGROUND THREAD
        thread = threading.Thread(target=run_heavy_ai_tasks)
        thread.daemon = True # Ensures thread dies when server stops
        thread.start()
        
        print("------------------------------------------------")
        
    except Exception as e:
        print(f"❌ CRITICAL ERROR: {e}")

# ---------- API Endpoints (Standard) ----------
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user_id = data.get('userIdentifier')
    password = data.get('password')
    
    if not user_id or not password: 
        return jsonify({'message': 'Missing credentials'}), 400
    
    # Find user and validate
    user = next((u for u in USERS if u['userIdentifier'] == user_id), None)
    if not user: 
        return jsonify({'message': 'Invalid user'}), 401
    
    if not check_password_hash(user['password_hash'], password): 
        return jsonify({'message': 'Invalid password'}), 401
    
    # Generate token with role
    token = jwt.encode({
        'userIdentifier': user['userIdentifier'], 
        'role': user['role'], 
        'exp': datetime.datetime.now() + datetime.timedelta(hours=1)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'token': token, 
        'role': user['role'],
        'userIdentifier': user['userIdentifier']
    }), 200

def token_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token: return jsonify({'message': 'Token missing'}), 401
        try:
            token = token.split()[1]
            decoded = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            request.user_role = decoded['role']  # Store role in request for endpoint checks
        except: 
            return jsonify({'message': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    return decorated

# Role-based decorators
def analyst_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(request, 'user_role') or request.user_role != 'analyst':
            return jsonify({'message': 'Analyst access required'}), 403
        return f(*args, **kwargs)
    return decorated

@app.route('/api/dashboard/metrics', methods=['GET'])
@token_required
def dashboard_metrics():
    return jsonify(APP_CACHE["metrics"]) if APP_CACHE["metrics"] else jsonify({"error": "Loading..."})

# Analyst-only endpoint for DashboardView2.vue
@app.route('/api/dashboard/analyst', methods=['GET'])
@token_required
@analyst_required
def dashboard_analyst():
    """Limited dashboard data for analysts - only metrics, pie chart, emergency issues"""
    return jsonify({
        "metrics": APP_CACHE["metrics"] or {"error": "Loading..."},
        "sentiment_pie": APP_CACHE["sentiment_pie"] or {"error": "Loading..."},
        "emergency_issues": APP_CACHE["emergency_issues"] or [],
        "routing_stats":APP_CACHE["routing_stats"] or [],
        "feedback_table":APP_CACHE["feedback_table"]
    })

@app.route('/api/dashboard/emergencyissues', methods=['GET'])
@token_required
def dashboard_emergency_issues():
    # Return "Calculating" if background thread isn't done
    if APP_CACHE["emergency_issues"]: return jsonify(APP_CACHE["emergency_issues"])
    return jsonify([]), 200 # Return empty list temporarily

@app.route('/api/dashboard/pie', methods=['GET'])
@token_required
def pie_chart():
    return jsonify(APP_CACHE["sentiment_pie"]) if APP_CACHE["sentiment_pie"] else jsonify({"error": "Loading..."})

@app.route('/api/feedback/list', methods=['GET'])
@token_required
def feedback_list():
    return jsonify(APP_CACHE["feedback_table"]) if APP_CACHE["feedback_table"] else jsonify({"error": "Loading..."})

@app.route('/api/action_center/routing', methods=['GET'])
@token_required
def action_center_routing():
    # Return specific status if still calculating
    if APP_CACHE["routing_stats"].get("status") == "calculating":
        return jsonify({"status": "calculating", "Department_Distribution": {}})
    return jsonify(APP_CACHE["routing_stats"])

@app.route('/api/recommender', methods=['POST'])
@token_required
def recommender():
    try:
        data = request.get_json(force=True)
        return page_4_recommender.generate_review_recommendation(data.get("review_text", "").strip(), data.get("ticketID", ""))
    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route('/api/datequery', methods=['POST'])
@token_required
def date_query():
    try:
        data = request.get_json(force=True)
        return page_5_date_range_query.analyze_feedbacks(str(data.get("period", "")), str(data.get("start_date", "")), str(data.get("end_date", "")))
    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route('/api/action_center', methods=['POST'])
@token_required
def action_center():
    try:
        data = request.get_json(force=True)
        return page_6_action_center.analyze_branch_mode(str(data.get("branch", "")), str(data.get("mode", "")))
    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route('/api/mail/response', methods=["POST"])
def send_response():
    try:
        data = request.get_json(force=True)
        for feedback in APP_CACHE["feedback_table"]:
            if feedback["TicketID"] == data["ticketID"]:
                # Get the comm email
                sendee_email = feedback["CommunicationEmail"]
                # get the response text 
                responseText = data["response"]
                # Send email
                msg = Message(
                    subject=f"Bank Response on Feedback",
                    recipients=[sendee_email],
                    body=responseText,
                    sender=app.config['MAIL_DEFAULT_SENDER']
                )

                try:
                    with app.app_context():
                        mail.send(msg)
                    
                except Exception as e:
                    return jsonify({"status": "error", "error": str(e)}), 500
                
                # Update resolve status
                feedback["ResolveStatus"] = True
                # Update closeBy
                feedback["ClosedBy"] = data["closedBy"]

                return jsonify({"message": "success"})

    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route('/api/mail/bulk_response', methods=["POST"])
@token_required
def send_bulk_response():
    try:
        data = request.get_json(force=True)
        for feedback_db in APP_CACHE["feedback_table"]:
            for feedback_req in data["feedbacks"]:
                if feedback_db["TicketID"] == feedback_req["TicketID"]:
                    # Get the comm email
                    sendee_email = feedback_db["CommunicationEmail"]
                    # get the response text 
                    responseText = data["response"]
                    # Send email
                    msg = Message(
                        subject=f"Bank Response on Feedback",
                        recipients=[sendee_email],
                        body=responseText,
                        sender=app.config['MAIL_DEFAULT_SENDER']
                    )

                    try:
                        with app.app_context():
                            mail.send(msg)
                        
                    except Exception as e:
                        return jsonify({"status": "error", "error": str(e)}), 500
                    
                    # Update resolve status
                    feedback_db["ResolveStatus"] = True
                    # Update closeBy
                    feedback_db["ClosedBy"] = data["closedBy"]

        return jsonify({"message": "success"})

    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route('/api/mail/department', methods=["POST"])
def send_review_notification():
    data = request.get_json(force=True)
    department_name = data.get("departmentName")
    department_summaries = APP_CACHE["routing_stats"]["Feedback_Summaries"][department_name]

    email_body = f"""Dear {department_name} team,\n\n\nPlease find attached the summary report from customer feedbacks.\n\n\n"""

    for intent in department_summaries:
        email_body += intent + "\n\n"
        email_body += department_summaries[intent]["summary"] + "\n\n\n"
    
    email_body += "Best regard,\nFeedback Analysis Team"

    department_emails = {
        "IT Support (Crashes/Bugs)": "it_support@bank.com",
        "Loans Dept (Rates/EMI)": "loans_support@bank.com",
        "Customer Service (Staff/Chat)": "customer_support@bank.com",
        "Payments & UPI (Failed Txns)": "payments@bank.com",
        "Security (Fraud/Login)": "security@bank.com",
        "Marketing (Rewards/UI)": "marketing@bank.com"
    }

    msg = Message(
        subject=f"Summary report from feedbacks",
        recipients=[department_emails[department_name]],
        body=email_body,
        sender=app.config['MAIL_DEFAULT_SENDER']
    )
    
    try:
        with app.app_context():
            mail.send(msg)
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500

# ---------- SMART STARTUP (Prevents Double Run) ----------
if __name__ == "__main__":
    # ONLY run this code in the WORKER process, not the WATCHER process
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        initialize_fast_tasks()
        print("🚀 Flask REST API Running (Background AI Started)...")
        print("👥 Users: admin@insightify.com (admin@123), analyst1@insightify.com (analyst@123), analyst2@insightify.com (analyst@123)")
    else:
        print("👀 Watcher Started...")

    app.run(debug=True, host="0.0.0.0", port=5000)
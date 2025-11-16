"""
Flask REST controller auto-generated for Feedback Analytics API.
Loads page_0_sentiment_analysis_ml at startup.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import datetime
from werkzeug.security import check_password_hash, generate_password_hash

import traceback

# ---------- Import backend modules ----------
import page_0_sentiment_analysis_ml
import page_2_metrics_generator
import page_2_emergency_issues_ml
import page_2_sentiment_summary_table_to_json
import page_3_feedback_list_table
import page_4_recommender


app = Flask(__name__)

# ---------- Secure Login and CORS ----------
CORS(app, origins=["http://localhost:5173"])

# Use a secure secret key in production (load from env variable)
app.config['SECRET_KEY'] = 'user_defined_flask_secret_key'

# Admin user with hashed password
admin_user = {
    'userIdentifier': 'admin@insightify.com',
    'password_hash': generate_password_hash('admin@123'),
    'role': 'admin'
}

# ---------- Initialize ML / sentiment engine ----------
print("Initializing sentiment analysis (page_0)...")
try:
    page_0_sentiment_analysis_ml.main()
    print("Initialization complete ✅")
except Exception as e:
    print("Initialization failed ❌:", e)


# ---------- Import backend modules ----------
import page_5_date_range_query
import page_6_action_center


# ---------- API Endpoints ----------

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    user_id = data.get('userIdentifier')
    password = data.get('password')

    if not user_id or not password:
        return jsonify({'message': 'Missing credentials'}), 400

    if user_id != admin_user['userIdentifier']:
        return jsonify({'message': 'Invalid user'}), 401

    if not check_password_hash(admin_user['password_hash'], password):
        return jsonify({'message': 'Invalid password'}), 401

    token = jwt.encode({
        'userIdentifier': admin_user['userIdentifier'],
        'role': admin_user['role'],
        'exp': datetime.datetime.now() + datetime.timedelta(hours=1)
    }, app.config['SECRET_KEY'], algorithm='HS256')

    return jsonify({'token': token, 'role': admin_user['role']}), 200

def token_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            bearer = request.headers['Authorization']
            token = bearer.split()[1] if len(bearer.split()) > 1 else None
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            if data['role'] != 'admin':
                return jsonify({'message': 'Unauthorized'}), 403
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated

@app.route('/api/dashboard/metrics', methods=['GET'])
@token_required
def dashboard_metrics():
    try:
        return page_2_metrics_generator.calculate_customer_metrics()
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


@app.route('/api/dashboard/emergencyissues', methods=['GET'])
def dashboard_emergency_issues():
    try:
        return page_2_emergency_issues_ml.analyze_emergency_issues()
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


@app.route('/api/dashboard/pie', methods=['GET'])
def pie_chart():
    try:
        return page_2_sentiment_summary_table_to_json.generate_sentiment_summary()
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


@app.route('/api/feedback/list', methods=['GET'])
def feedback_list():
    try:
        return page_3_feedback_list_table.generate_feedback_table()
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


@app.route('/api/recommender', methods=['POST'])
def recommender():
    try:
        data = request.get_json(force=True)
        # ✅ Extract & normalize branch/mode fields safely
        review_text = data.get("review_text", "").strip()
        return  page_4_recommender.generate_review_recommendation(review_text)
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


@app.route('/api/datequery', methods=['POST'])
def date_query():
    try:
        data = request.get_json(force=True)
        # ✅ Extract & normalize branch/mode fields safely
        period = str(data.get("period", "")).strip()
        start_date = str(data.get("start_date", "")).strip()
        end_date = str(data.get("end_date", "")).strip()
        return page_5_date_range_query.analyze_feedbacks(period, start_date, end_date)
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


@app.route('/api/action_center', methods=['POST'])
def action_center():
    try:
        data = request.get_json(force=True)
        # ✅ Extract & normalize branch/mode fields safely
        branch = str(data.get("branch", "")).strip()
        mode = str(data.get("mode", "")).strip()
        return page_6_action_center.analyze_branch_mode(branch, mode)
    except Exception as e:
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500


# ---------- App Startup ----------
if __name__ == "__main__":
    print("🚀 Starting Flask REST API...")
    app.run(debug=True, host="0.0.0.0", port=5000)
    print("🚀 Flask REST API ended.")

## Software Engineering project - Banking App (Insightify)
The goal of this Web App is to aid Managers and Data Analysts in the Bank to quickly address the customers' complaints by leveraging the power of Generative AI 

### Clone the GitHub Repository
- Clone the repo to your local machine
    - git clone https://github.com/Kjdc24/soft-engg-project-sep-2025-se-SEP-33.git

### Google AI Studio API Key
- Customer feedback summaries are obtained using Gemini API key which allows 30 requests per minute
- API key needs to be generated and stored in .env file in backend folder with key name "GEMINI_API_KEY"
    - Generate API key from here, https://aistudio.google.com/

### Steps to run the Frontend code
- Navigate to the frontend directory,
    - cd frontend
- Install npm from https://nodejs.org/en if not present
- Install node modules using command,
    - npm install
- Start the frontend server using command,
    - npm run dev
- Frontend runs on http://localhost:5173/
    - Follow this link to view the Insightify app

### Steps to run the Backend code
- Navigate to the backend folder 
    - cd backend
- Create a virtual environment named *venv_name* using the command,
    - python -m venv venv_name
- Activate the created virtual environment (venv_name) in command prompt using the command,
    - .\venv_name\Scripts\activate
- Install the necessary backend modules using the command,
    - pip install -r requirements.txt
- Start the backend server using the command,
    - python rest_controller.py
- Backend runs on http://127.0.0.1:5000/

### Credentials to login
admin_user = {
    'userIdentifier': 'admin@insightify.com',
    'password_hash': generate_password_hash('admin@123'),
    'role': 'admin'
}

analyst1_user = {
    'userIdentifier': 'analyst1@insightify.com',
    'password_hash': generate_password_hash('analyst@123'),
    'role': 'admin'
}

analyst2_user = {
    'userIdentifier': 'analyst2@insightify.com',
    'password_hash': generate_password_hash('analyst@123'),
    'role': 'analyst'
}

### MailHog
- Download the mailhog .exe file from https://sourceforge.net/projects/mailhog.mirror/
- Open the downloaded .exe file to start MailHog
- Open http://localhost:8025/ to see if the UI is visible
    - All mails appear hear

### Features 
- Feature 1: Intent-Based Feedback Routing System
    - Instead of just categorizing sentiment, the AI identifies the intent behind each feedback (e.g., Complaint, Suggestion, Appreciation, Query) and automatically routes it to the right department — like IT Support for “app crash issues” or Loans Division for “interest rate concerns.”

- Feature 2: Root-Cause Insight Generator
    - The AI doesn’t just categorize feedback — it auto-summarizes probable root causes and groups similar complaints using clustering (e.g., “Most ‘loan delay’ complaints come from Branch X”).

- Feature 3: Automated Response Assistant with Manager Approval
    - Generate draft replies to customer feedback that managers can review/edit before sending.
    - Example: “We’re sorry for your experience with our mobile app. Our team has already escalated this to improve login performance.”

- Feature 4: Sentiment analysis
    - Classification of sentiments as positive or negative based on customer feedbacks
    - Pie chart to depict the overview 

- Feature 5: Emergency issue identifier
    - Listing down of top three category of issues and their respective feedback messages 

- Feature 6: Summary of feedbacks (Weekly, Monthly and Yearly)
    - Feedback volume, Top 3 complaints, Active branches and complaints per mode (App/Branch)
    - Graphical representation of its variation over the selected period
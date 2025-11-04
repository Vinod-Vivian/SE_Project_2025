<script>
export default {
  name: 'AIResponsesView',
  data() {
    return {
      notifications: 3, // dummy notification count
      responses: [
        {
          complaint: {
            text: "Need option for mini-statement download",
            category: "App request",
            sentiment: "Neutral"
          },
          ai_response:"You can already download your mini-statement in your app under Account --> Options."
        },
        {
          complaint: {
            text: "Delay in card delivery",
            category: "Service Query",
            sentiment: "Negative"
          },
          ai_response: "We apologize for the inconvenience caused. This has been escalated to concerned authorities and we'll fastrack the delivery of your card."
        },
        {
          complaint: {
            text: "Rude branch staff",
            category: "Complaint",
            sentiment: "Negative"
          },
          ai_response: "We extremely apologize for the unfortunate experience. This issue has been escalated and investigations are ongoing for corrective action."
        }
      ]
    };
  },
  methods: {
    logout() {
      this.$router.push('/');
    },
    viewNotifications() {
      alert('View notifications clicked (dummy)');
    },
    navigate(section) {
      this.$router.push({ name: section });
    },
    approve() {
      alert("Message sent to customer email");
    },
    edit(){
      this.$router.push("/airesponses");
    },
    reject() {
      this.$router.push("/airesponses");
    }
  }
};
</script>

<template>
  <div class="app-container">
    <!-- Top Bar -->
    <header class="top-bar">
      <div class="app-name">Insightify</div>
      <div class="top-bar-right">
        <button @click="logout" class="logout-btn">Logout</button>
        <div class="notification-bell" @click="viewNotifications">
          🔔 <span v-if="notifications > 0" class="badge">{{ notifications }}</span>
        </div>
      </div>
    </header>
    
    <!-- Main content area -->
    <div class="main-content">
      <!-- Left Navbar -->
      <nav class="side-nav">
        <ul>
          <li><a href="#" @click.prevent="navigate('dashboard')">Dashboard</a></li>
          <li><a href="#" @click.prevent="navigate('feedback')">Feedback</a></li>
          <li class="active"><a href="#" @click.prevent="navigate('airesponses')">AI responses</a></li>
          <li><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li>
        </ul>
      </nav>

      <!-- Content area split -->
      <div class="content-area">
        <div v-for="(response, index) in responses" :key="index" class="complaint-response-card">

          <div class="feedback">
            <h3 class="feedback-head">Feedback Detail:</h3>
            <div class="feedback-content">
              <div class="feedback-content-text"><b>Feedback/complaint: </b>{{ response.complaint.text}}</div>
              <div class="feedback-content-category"><b>Category: </b>{{ response.complaint.category }}</div>
              <div class="feedback-content-sentiment"><b>Sentiment: </b>{{ response.complaint.sentiment }}</div>
            </div>
          </div>
          <div class="response">
            <h3 class="response-head">AI Generated Response:</h3>
            <div class="response-content">
              {{ response.ai_response }}
            </div>
          </div>
          <div class="action-btns-array">
            <button class="action-btn btn-blue" @click="approve">Approve & Send</button>
            <button class="action-btn btn-yel" @click="edit">Edit</button>
            <button class="action-btn btn-red" @click="reject">Reject</button>
          </div>

        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.app-container {
  font-family: Arial, sans-serif;
  display: flex;
  flex-direction: column;
  height: 100vh;
}
.top-bar {
  background-color: #007bff;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  height: 48px;
}
.app-name {
  font-size: 1.25rem;
  font-weight: bold;
}
.top-bar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}
.logout-btn {
  background-color: #ff4d4f;
  border: none;
  padding: 6px 12px;
  color: white;
  border-radius: 4px;
  cursor: pointer;
}
.notification-bell {
  position: relative;
  cursor: pointer;
  font-size: 1.5rem;
}
.badge {
  position: absolute;
  top: -6px;
  right: -6px;
  background: red;
  color: white;
  font-size: 0.6rem;
  padding: 2px 5px;
  border-radius: 50%;
}
.main-content {
  display: flex;
  flex: 1;
  overflow: hidden;
}
.side-nav {
  width: 180px;
  background-color: #f5f5f5;
  padding: 16px;
  box-shadow: 2px 0 5px rgba(0,0,0,0.1);
}
.side-nav ul {
  list-style: none;
  padding: 0;
}
.side-nav li {
  margin-bottom: 12px;
}
.side-nav li a {
  color: #333;
  text-decoration: none;
  font-weight: 500;
  display: block;
  padding: 8px;
  border-radius: 4px;
}
.side-nav li.active a {
  background-color: #007bff;
  color: white;
}
.content-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 16px;
  gap: 20px;
  overflow-y: auto;
}

.category-overview div {
  margin: 6px 0;
  font-weight: 600;
}
.btn-view-details, .btn-export-pdf {
  background-color: #007bff;
  color: white;
  border: none;
  padding: 10px 14px;
  cursor: pointer;
  font-weight: 600;
  border-radius: 4px;
  transition: background-color 0.3s ease;
}
.btn-view-details:hover, .btn-export-pdf:hover {
  background-color: #0056b3;
}
.right-half .emerging-issues {
  margin-bottom: 18px;
}

.complaint-response-card{
  border: 3px solid black;
  border-radius: 10px;
  padding:10px;
}

.feedback {
  background-color: rgb(237, 226, 12);
}

.response {
  background-color: lightblue;
}

.feedback-head, .response-head {
  margin: 5px 0;
}

.feedback-content-text, .feedback-content-category, .feedback-content-sentiment {
  margin: 5px 0;
}

.action-btns-array{
  display: flex;
  justify-content: center;
}

.action-btn {
  margin: 0 2px;
  color: white;
  border: none;
  padding: 10px 14px;
  cursor: pointer;
  font-weight: 600;
  border-radius: 4px;
  transition: background-color 0.3s ease;
}

.btn-blue {
  background-color: #007bff9e;
  border: 2px solid #007bff;
}

.btn-blue:hover {
  background-color: #0056b3;
  border: none;
}

.btn-yel {
  background-color: #f2f83480;
  border: 2px solid #f2f834;
  color: black;
}

.btn-yel:hover {
  background-color: #dae02e;
  border: none;
}

.btn-red {
  background-color: #ff08008e;
  border: 2px solid #ff0800;
}

.btn-red:hover {
  background-color: #ce0700;
  border: none;
}

.feedback, .response {
  border: 1px solid black;
  border-radius: 8px;
  padding:5px;
}

.feedback, .response, .action-buttons {
  margin: 10px;
}
</style>

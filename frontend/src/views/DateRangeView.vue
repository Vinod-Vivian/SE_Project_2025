<script>
export default {
  name: 'DateRangeView',
  data() {
    return {
      notifications: 3, // dummy notification count
      weekly_summary: {
        feedback_vol: 1000,
        t3_complaints: ["Loan Closure", "Card Delivery", "Portal Access"],
        sentiment_change: -0.85,
        active_branches: ["East Patel Nagar", "Janakpuri", "Connaught Place"],
        active_products: ["Savings Account", "Credit Card", "Fixed Deposit"],
      },
      monthly_summary: {
        sentiment_trend: [5.9, 5.2, 5.04, 5.5],
        nps_trend: [9.5, 9.4, 9.4, 9.4],
        mom_nps: -0.01,
        mom_sentiment: 0.5
      },
      yearly_summary: {
        sentiment_trend: [45.9, 51.2, 50.04, 50.5],
        top_improving_areas: ["Savings Account", "Credit Card"],
        top_declining_areas: ["Loans", "Mutual Funds"],
        nps_avg: 9.0,
        sentiment_avg: 5.0,
        complaints_closed: 1000,
        cust_retention: 50,
        emerge_topics: ["Chatbot issues", "Portal Access"]
      }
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
          <li><a href="#" @click.prevent="navigate('airesponses')">AI responses</a></li>
          <li class="active"><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li>
        </ul>
      </nav>

      <!-- Content area split -->
      <div class="content-area">
        <!-- Left half -->
        <section class="left-half">
          <div class="pie-chart-container">
            <p> <b>Weekly</b> </p>
          </div>
          <div class="dashboard">
            <div class="card">
              <div class="title">Feedback Volume</div>
              <div class="content">{{ weekly_summary.feedback_vol }}</div>
            </div>
            <div class="card">
              <div class="title">Sentiment Change</div>
              <div class="content">{{ weekly_summary.sentiment_change }}%</div>
            </div>
            <div class="card">
              <div class="title">Top 3 Complaints</div>
              <div class="content">
                <ul v-for="(complaint, index) in weekly_summary.t3_complaints" :key="index">
                  <li>{{ complaint }}</li>
                </ul>
              </div>
            </div>
            <div class="card">
              <div class="title">Active Branches</div>
              <div class="content">
                <ul v-for="(branch, index) in weekly_summary.active_branches" :key="index">
                  <li>{{ branch }}</li>
                </ul>
              </div>
            </div>
            <div class="card">
              <div class="title">Active Products</div>
              <div class="content">
                <ul v-for="(product, index) in weekly_summary.active_products" :key="index">
                  <li>{{ product }}</li>
                </ul>
              </div>
            </div>
          </div>
        </section>

        <!-- Middle half -->
        <section class="right-half">
          <div class="pie-chart-container">
            <p> <b>Monthly</b> </p>
          </div>
          <div class="dashboard">
            <div class="card">
              <div class="title">Sentiment Trend</div>
              <div class="content">
                <svg viewBox="0 0 100 50" width="220" height="100" style="background:#f9f9f9;border:1px solid #ccc;">
                  <polyline fill="none" stroke="#2196F3" stroke-width="3" points="0,30 20,10 40,15 60,5 80,25 100,20" />
                  <text x="0" y="45" font-size="5" fill="#666">Jan</text>
                  <text x="20" y="45" font-size="5" fill="#666">Feb</text>
                  <text x="40" y="45" font-size="5" fill="#666">Mar</text>
                  <text x="60" y="45" font-size="5" fill="#666">Apr</text>
                  <text x="80" y="45" font-size="5" fill="#666">May</text>
                  <text x="100" y="45" font-size="5" fill="#666">Jun</text>
                </svg>
              </div>
            </div>
            <div class="card">
              <div class="title">Net Promoter Score(NPS) Trend</div>
              <div class="content">
                <svg viewBox="0 0 100 50" width="220" height="100" style="background:#f9f9f9;border:1px solid #ccc;">
                  <polyline fill="none" stroke="#2196F3" stroke-width="3" points="0,30 20,10 40,15 60,5 80,25 100,20" />
                  <text x="0" y="45" font-size="5" fill="#666">Jan</text>
                  <text x="20" y="45" font-size="5" fill="#666">Feb</text>
                  <text x="40" y="45" font-size="5" fill="#666">Mar</text>
                  <text x="60" y="45" font-size="5" fill="#666">Apr</text>
                  <text x="80" y="45" font-size="5" fill="#666">May</text>
                  <text x="100" y="45" font-size="5" fill="#666">Jun</text>
                </svg>
              </div>
            </div>
            <div class="card">
              <div class="title">Month on Month % change (NPS)</div>
              <div class="content">{{ monthly_summary.mom_nps }}%</div>
            </div>
            <div class="card">
              <div class="title">Month on Month % change (Sentiment)</div>
              <div class="content">{{ monthly_summary.mom_sentiment }}%</div>
            </div>
          </div>
        </section>

        <!-- Right half -->
        <section class="right-half">
          <div class="pie-chart-container">
            <p> <b>Yearly</b> </p>
          </div>
          <div class="dashboard">
            <div class="card">
              <div class="title">Sentiment Trend</div>
              <div class="content">
                <svg viewBox="0 0 100 50" width="220" height="100" style="background:#f9f9f9;border:1px solid #ccc;">
                  <polyline fill="none" stroke="#2196F3" stroke-width="3" points="0,30 20,10 40,15 60,5 80,25 100,20" />
                  <text x="0" y="45" font-size="5" fill="#666">Jan</text>
                  <text x="20" y="45" font-size="5" fill="#666">Feb</text>
                  <text x="40" y="45" font-size="5" fill="#666">Mar</text>
                  <text x="60" y="45" font-size="5" fill="#666">Apr</text>
                  <text x="80" y="45" font-size="5" fill="#666">May</text>
                  <text x="100" y="45" font-size="5" fill="#666">Jun</text>
                </svg>
              </div>
            </div>
            <div class="card">
              <div class="title">Top Improving Areas</div>
              <div class="content">
                <ul v-for="(area, index) in yearly_summary.top_improving_areas" :key="index">
                  <li>{{ area }}</li>
                </ul>
              </div>
            </div>
            <div class="card">
              <div class="title">Top Declining Areas</div>
              <div class="content">
                <ul v-for="(area, index) in yearly_summary.top_declining_areas" :key="index">
                  <li>{{ area }}</li>
                </ul>
              </div>
            </div>
            <div class="card">
              <div class="title">Net Promoter Score(NPS) Average</div>
              <div class="content">{{ yearly_summary.nps_avg }}%</div>
            </div>
            <div class="card">
              <div class="title">Sentiment Average</div>
              <div class="content">{{ yearly_summary.sentiment_avg }}</div>
            </div>
            <div class="card">
              <div class="title">Complaints Closed</div>
              <div class="content">{{ yearly_summary.complaints_closed }}</div>
            </div>
            <div class="card">
              <div class="title">Customer Retention</div>
              <div class="content">{{ yearly_summary.cust_retention }}%</div>
            </div>
            <div class="card">
              <div class="title">Emerging Topics</div>
              <div class="content">
                <ul v-for="(topic, index) in yearly_summary.emerge_topics" :key="index">
                  <li>{{ topic }}</li>
                </ul>
              </div>
            </div>
          </div>
        </section>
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
.left-half, .right-half {
  flex: 1;
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.07);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.pie-chart-container {
  display: flex;
  justify-content: center;
  margin-bottom: 12px;
  font-size: 24px;
}
.category-overview div {
  margin: 6px 0;
  font-weight: 100;
  display: grid;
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
.line-chart-label {
  margin-top: 6px;
  font-size: 0.8rem;
  color: #555;
  text-align: center;
}

.dashboard {
  margin: 6px 0;
  font-weight: 100;
  display: grid;
  /* grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); */
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  padding: 20px;
  align-items: stretch;
}

.card {
  border: 2px solid black;
  border-radius: 12px;
  padding: 15px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 10px;
  background-color: #fafafa;
}

.title {
  font-weight: bold;
  font-size: 1.1rem;
  margin-bottom: 10px;
}

.content {
  font-size: 1rem;
}
</style>

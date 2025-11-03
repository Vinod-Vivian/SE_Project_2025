<script>
export default {
  name: 'DashboardView',
  data() {
    return {
      notifications: 3 // dummy notification count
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
    viewDetails() {
      alert('View Feedback Details clicked (dummy)');
    },
    exportPDF() {
      alert('Export PDF report clicked (dummy)');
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
          <li class="active"><a href="#" @click.prevent="navigate('dashboard')">Dashboard</a></li>
          <li><a href="#" @click.prevent="navigate('feedback')">Feedback</a></li>
          <li><a href="#" @click.prevent="navigate('airesponses')">AI responses</a></li>
          <li><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li>
        </ul>
      </nav>

      <!-- Content area split -->
      <div class="content-area">
        <!-- Left half -->
        <section class="left-half">
          <div class="pie-chart-container">
            <!-- Dummy Pie Chart with SVG -->
            <svg viewBox="0 0 32 32" width="150" height="150">
              <circle r="16" cx="16" cy="16" fill="#ddd" />
              <circle r="16" cx="16" cy="16" fill="transparent" stroke="#4CAF50" stroke-width="32" stroke-dasharray="20 12 8" stroke-dashoffset="25" transform="rotate(-90 16 16)" />
              <text x="16" y="16" text-anchor="middle" dy="6" font-size="6" fill="#333">Sentiment Pie-Chart</text>
            </svg>
          </div>
          <div class="category-overview">
            <div>App requests: 540</div>
            <div>Service queries: 410</div>
            <div>Complaints: 250</div>
            <div>Staff interaction: 60</div>
          </div>
          <button class="btn-view-details" @click="viewDetails">View Feedback Details</button>
        </section>

        <!-- Right half -->
        <section class="right-half">
          <div class="emerging-issues">
            <h3>Emerging Issues</h3>
            <ol>
              <li>Card delivery delays (92 mentions)</li>
              <li>Mini-statement confusion (45 mentions)</li>
              <li>App speed issues (33 mentions)</li>
            </ol>
          </div>

          <!-- Dummy Line Chart with SVG -->
          <div class="line-chart-container">
            <svg viewBox="0 0 100 50" width="300" height="100" style="background:#f9f9f9;border:1px solid #ccc;">
              <polyline fill="none" stroke="#2196F3" stroke-width="3" points="0,30 20,10 40,15 60,5 80,25 100,20" />
              <text x="0" y="45" font-size="5" fill="#666">Jan</text>
              <text x="20" y="45" font-size="5" fill="#666">Feb</text>
              <text x="40" y="45" font-size="5" fill="#666">Mar</text>
              <text x="60" y="45" font-size="5" fill="#666">Apr</text>
              <text x="80" y="45" font-size="5" fill="#666">May</text>
              <text x="100" y="45" font-size="5" fill="#666">Jun</text>
            </svg>
            <div class="line-chart-label">Net Promotor Score (NPS) variation over time</div>
          </div>

          <button class="btn-export-pdf" @click="exportPDF">Export PDF report</button>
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
.line-chart-label {
  margin-top: 6px;
  font-size: 0.8rem;
  color: #555;
  text-align: center;
}
</style>

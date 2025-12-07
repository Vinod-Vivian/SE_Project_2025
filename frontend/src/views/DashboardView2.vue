<!-- DashboardView2.vue - Full Analyst Access Updated -->

<script>
import PieChart from '@/components/PieChart.vue';
import DepartmentBarChart from '@/components/DepartmentBarChart.vue';
import ResolutionBarChart from '@/components/ResolutionBarChart.vue';
import { notificationStore } from '@/notificationStore';

export default {
  name: 'DashboardView2',
  setup() {
    const pendingStore = notificationStore();
    return { pendingStore };
  },
  data() {
    return {
      notifications: 0,
      pieChartData: null,
      departmentData: null,
      resolutionData: null,
      emergencyIssues: [],
      categoryOverview: [],
      loading: false,  // Single loading state
      error: null,     // Single error state
      showModal: false,
      modalExamples: [],
      modalCategory: '',
    };
  },
  components: {
    PieChart,
    DepartmentBarChart,
    ResolutionBarChart,
  },
  computed: {
    limitedEmergencyIssues() {
      return this.emergencyIssues.slice(0, 3);
    }
  },
  methods: {
    logout() {
      localStorage.removeItem('authToken');
      localStorage.removeItem('userRole');
      localStorage.removeItem('userIdentifier');
      this.$router.push('/');
    },
    viewNotifications() {
      this.$router.push('/feedback');
    },
    navigate(section) {
      this.$router.push({ name: section });
    },
    viewDetails() {
      this.$router.push('/feedback');
    },
    exportPDF() {
      const mainContent = this.$el.querySelector('.main-content');
      const clone = mainContent.cloneNode(true);

      const sideNav = clone.querySelector('.side-nav');
      if (sideNav) sideNav.remove();

      const viewDetailsBtn = clone.querySelector('.btn-view-details');
      if (viewDetailsBtn) viewDetailsBtn.remove();

      const exportPdfBtn = clone.querySelector('.btn-export-pdf');
      if (exportPdfBtn) exportPdfBtn.remove();

      const replaceCanvasWithImage = (originalSelector, cloneSelector) => {
        const origCanvas = this.$el.querySelector(originalSelector);
        const cloneContainer = clone.querySelector(cloneSelector);
        if (origCanvas && cloneContainer) {
          const img = new Image();
          img.src = origCanvas.toDataURL('image/png');

          const headers = cloneContainer.querySelectorAll('h2, h3');
          cloneContainer.innerHTML = '';
          headers.forEach(header => cloneContainer.appendChild(header));
          cloneContainer.appendChild(img);
        }
      };

      replaceCanvasWithImage('.pie-chart-container canvas', '.pie-chart-container');
      replaceCanvasWithImage('.dept-chart-container canvas', '.dept-chart-container');
      replaceCanvasWithImage('.resolution-chart-container canvas', '.resolution-chart-container');

      const htmlContent = `
        <html>
          <head>
            <title>Analyst Dashboard Report</title>
            <style>
              body { font-family: Arial, sans-serif; margin: 20px; }
              h2, h3 { color: #007bff; }
              ul { padding-left: 20px; list-style-type: disc;}
              .bar-chart-wrapper, .pie-chart-container img, .dept-chart-container img, .resolution-chart-container img {
                max-width: 100%;
                height: auto !important;
              }
            </style>
          </head>
          <body>
            ${clone.innerHTML}
          </body>
        </html>
      `;

      const blob = new Blob([htmlContent], { type: 'text/html' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'analyst-dashboard-report.html';
      a.click();
      URL.revokeObjectURL(url);
    },
    
    // SINGLE ENDPOINT - FULL ANALYST ACCESS
    async fetchAnalystDashboardData() {
      const token = localStorage.getItem("authToken");
      if (!token) {
        this.error = 'Please login again';
        return;
      }

      this.loading = true;
      this.error = null;

      try {
        const response = await fetch('http://localhost:5000/api/dashboard/analyst', {
          method: "GET",
          headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json"
          }
        });

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.message || 'Failed to fetch analyst data');
        }

        const data = await response.json();

        // 1. Pie Chart Data
        if (data.sentiment_pie && data.sentiment_pie.Sentiment_Summary) {
          this.pieChartData = {
            labels: Object.keys(data.sentiment_pie.Sentiment_Summary),
            datasets: [{
              data: Object.values(data.sentiment_pie.Sentiment_Summary).map(x => x.Count),
              backgroundColor: ['#F87979', '#86B987']
            }]
          };
        }

        // 2. Department Distribution (routing_stats)
        if (data.routing_stats && data.routing_stats.Department_Distribution) {
          this.departmentData = {
            labels: Object.keys(data.routing_stats.Department_Distribution),
            datasets: [{
              label: 'Department Distribution',
              data: Object.values(data.routing_stats.Department_Distribution),
              backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40']
            }]
          };
        }

        // 3. Resolution Status (from feedback_table)
        if (data.feedback_table && Array.isArray(data.feedback_table)) {
          const closedByCounts = {};
          data.feedback_table.forEach(item => {
            const closedBy = item.ClosedBy || 'Unknown';
            closedByCounts[closedBy] = (closedByCounts[closedBy] || 0) + 1;
          });

          this.resolutionData = {
            labels: Object.keys(closedByCounts),
            datasets: [{
              label: 'Resolution by User',
              data: Object.values(closedByCounts),
              backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0']
            }]
          };
        }

        // 4. Emergency Issues
        if (data.emergency_issues && Array.isArray(data.emergency_issues)) {
          this.emergencyIssues = data.emergency_issues;
          this.categoryOverview = data.emergency_issues.map(item => ({
            category: item.Category,
            count: item.Count,
          }));
        }

      } catch (err) {
        console.error('Analyst dashboard fetch error:', err);
        this.error = err.message;
        // Reset all data on error
        this.pieChartData = null;
        this.departmentData = null;
        this.resolutionData = null;
        this.emergencyIssues = [];
        this.categoryOverview = [];
      } finally {
        this.loading = false;
      }
    },

    openModal(category, examples) {
      this.modalCategory = category;
      this.modalExamples = examples;
      this.showModal = true;
    },
    closeModal() {
      this.showModal = false;
      this.modalExamples = [];
      this.modalCategory = '';
    }
  },
  mounted() {
    this.fetchAnalystDashboardData();
  }
};
</script>

<template>
  <div class="app-container">
    <!-- Top Bar -->
    <header class="top-bar">
      <div class="app-name">Insightify Analyst</div>
      <div class="top-bar-right">
        <button @click="logout" class="logout-btn">Logout</button>
        <div class="notification-bell" @click="viewNotifications">
          🔔 <span class="badge">{{ pendingStore.pendingCount }}</span>
        </div>
      </div>
    </header>

    <!-- Main content area -->
    <div class="main-content">
      <!-- Left Navbar -->
      <nav class="side-nav">
        <ul>
          <li class="active"><a href="#" @click.prevent="navigate('dashboard2')">Dashboard</a></li>
          <!-- <li><a href="#" @click.prevent="navigate('feedback')">Feedback</a></li>
          <li><a href="#" @click.prevent="navigate('airesponses')">AI responses</a></li>
          <li><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li> -->
        </ul>
      </nav>

      <!-- Content area split -->
      <div class="content-area">
        <!-- Left half -->
        <section class="left-half">
          <!-- Global Loading/Error -->
          <div v-if="loading" class="loading-global">Loading analyst dashboard...</div>
          <div v-else-if="error" class="error-global">{{ error }}</div>

          <!-- Charts Row - FULL ACCESS -->
          <div class="charts-row">
            <div class="pie-chart-container">
              <h2>Overall Feedback</h2>
              <PieChart v-if="pieChartData" :data="pieChartData" />
              <div v-else class="chart-placeholder">No data available</div>
            </div>

            <div class="dept-chart-container">
              <h2>Department Distribution</h2>
              <DepartmentBarChart v-if="departmentData" :data="departmentData" />
              <div v-else class="chart-placeholder">No data available</div>
            </div>
          </div>

          <div class="category-overview">
            <h2>Category Overview</h2>
            <ul v-if="categoryOverview.length" class="scrollable-list">
              <li v-for="(item, idx) in categoryOverview" :key="idx">
                {{ item.category }}: {{ item.count }}
              </li>
            </ul>
            <div v-else class="chart-placeholder">No categories available</div>
          </div>

          <button class="btn-view-details" @click="viewDetails">View Feedback Details</button>
        </section>

        <!-- Right half - FULL ACCESS -->
        <section class="right-half">
          <div class="emergency-issues">
            <h2>Emergency Issues</h2>
            <ul v-if="limitedEmergencyIssues.length">
              <li v-for="(issue, idx) in limitedEmergencyIssues" :key="idx" 
                  style="cursor: pointer; user-select:none;" 
                  @click="openModal(issue.Category, issue.Examples)">
                {{ issue.Category }} ({{ issue.Count }})
              </li>
            </ul>
            <div v-else class="chart-placeholder">No emergency issues</div>
          </div>

          <div class="resolution-chart-container">
            <h2>Resolution Status</h2>
            <ResolutionBarChart v-if="resolutionData" :data="resolutionData" />
            <div v-else class="chart-placeholder">No resolution data</div>
          </div>

          <button class="btn-export-pdf" @click="exportPDF">Export PDF report</button>
        </section>
      </div>
    </div>

    <!-- Modal for examples -->
    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-content">
        <h3>{{ modalCategory }}</h3>
        <ul>
          <li v-for="(ex, i) in modalExamples" :key="i">{{ ex }}</li>
        </ul>
        <button @click="closeModal" class="close-btn">Close</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.scrollable-list {
  max-height: 100px;
  overflow-y: auto;
  padding-left: 20px;
  list-style-type: disc;
  margin: 0;
}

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
  flex-wrap: nowrap;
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

.charts-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.pie-chart-container, .dept-chart-container, .resolution-chart-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.pie-chart-container > .chart-container,
.dept-chart-container > .chart-container,
.resolution-chart-container > .chart-container {
  align-self: center;
  width: 100%;
  height: 250px;
}

.chart-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #6c757d;
  font-style: italic;
  background: #f8f9fa;
  border: 2px dashed #dee2e6;
  border-radius: 4px;
}

.loading-global {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 300px;
  font-size: 1.2rem;
  color: #007bff;
}

.error-global {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: #dc3545;
  font-weight: 600;
  text-align: center;
  flex-direction: column;
  gap: 10px;
}

.category-overview {
  margin-top: 0px;
}

.category-overview ul {
  padding-left: 20px;
  list-style-type: disc;
}

.category-overview li {
  margin-bottom: 8px;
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
  margin-top: auto;
}

.btn-view-details:hover, .btn-export-pdf:hover {
  background-color: #0056b3;
}

.emergency-issues ul {
  padding-left: 20px;
}

.emergency-issues li {
  margin-bottom: 8px;
  color: #007bff;
  text-decoration: underline;
  cursor: pointer;
  user-select: none;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 100;
}

.modal-content {
  background: white;
  padding: 20px;
  border-radius: 8px;
  max-width: 600px;
  max-height: 70vh;
  overflow-y: auto;
  box-shadow: 0 2px 8px rgba(0,0,0,0.3);
}

.close-btn {
  background: #007bff;
  color: white;
  border: none;
  padding: 8px 14px;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 10px;
}

.bar-chart-wrapper {
  height: 320px;
  width: 100%;
}
</style>

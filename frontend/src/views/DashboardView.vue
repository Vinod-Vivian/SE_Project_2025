<script>
import PieChart from '@/components/PieChart.vue';
import BarChart from '@/components/BarChart.vue';
import DepartmentBarChart from '@/components/DepartmentBarChart.vue';
import { notificationStore } from '@/notificationStore';

export default {
  name: 'DashboardView',
  setup() {
    const pendingStore = notificationStore();
    return { pendingStore };
  },
  data() {
    return {
      notifications: 0,
      pieChartData: null,
      metricsData: null,
      departmentData: null,
      emergencyIssues: [],
      categoryOverview: [],
      loadingPie: false,
      loadingBar: false,
      loadingDept: false,
      loadingEmerg: false,
      errorPie: null,
      errorBar: null,
      errorDept: null,
      errorEmerg: null,
      showModal: false,
      modalExamples: [],
      modalCategory: '',
    };
  },
  components: {
    PieChart,
    BarChart,
    DepartmentBarChart,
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

      // Remove navigation and buttons as before
      const sideNav = clone.querySelector('.side-nav');
      if (sideNav) sideNav.remove();

      const viewDetailsBtn = clone.querySelector('.btn-view-details');
      if (viewDetailsBtn) viewDetailsBtn.remove();

      const exportPdfBtn = clone.querySelector('.btn-export-pdf');
      if (exportPdfBtn) exportPdfBtn.remove();

      // Replace canvas with images but preserve headers
      const replaceCanvasWithImage = (originalSelector, cloneSelector) => {
        const origCanvas = this.$el.querySelector(originalSelector);
        const cloneContainer = clone.querySelector(cloneSelector);
        if (origCanvas && cloneContainer) {
          const img = new Image();
          img.src = origCanvas.toDataURL('image/png');

          // Find and keep header inside clone container
          const headers = cloneContainer.querySelectorAll('h2, h3');
          cloneContainer.innerHTML = ''; // Clear container
          headers.forEach(header => cloneContainer.appendChild(header));
          cloneContainer.appendChild(img);
        }
      };

      replaceCanvasWithImage('.pie-chart-container canvas', '.pie-chart-container');
      replaceCanvasWithImage('.dept-chart-container canvas', '.dept-chart-container');
      replaceCanvasWithImage('.bar-chart-container canvas', '.bar-chart-container');

      const htmlContent = `
        <html>
          <head>
            <title>Dashboard Report</title>
            <style>
              body { font-family: Arial, sans-serif; margin: 20px; }
              h2, h3 { color: #007bff; }
              ul { padding-left: 20px; list-style-type: disc;}
              .bar-chart-wrapper, .pie-chart-container img, .dept-chart-container img {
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
      a.download = 'dashboard-report.html';
      a.click();
      URL.revokeObjectURL(url);
    },
    async fetchPieChartData() {
      const token = localStorage.getItem("authToken");
      this.loadingPie = true;
      this.errorPie = null;
      try {
        const response = await fetch(
          'http://localhost:5000/api/dashboard/pie',{
            method: "GET",
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            }
          }
        );
        if (!response.ok) throw new Error('Failed to fetch pie chart data');
        const data = await response.json();

        this.pieChartData = {
          labels: Object.keys(data.Sentiment_Summary),
          datasets: [{
            data: Object.values(data.Sentiment_Summary).map(x => x.Count),
            backgroundColor: ['#F87979', '#86B987']
          }]
        };
      } catch (err) {
        this.errorPie = err.message;
      } finally {
        this.loadingPie = false;
      }
    },
    async fetchDepartmentData() {
      const token = localStorage.getItem("authToken");
      this.loadingDept = true;
      this.errorDept = null;
      try {
        const response = await fetch(
          'http://127.0.0.1:5000/api/action_center/routing',{
            method: "GET",
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            }
          }
        );
        if (!response.ok) throw new Error('Failed to fetch department data');
        const data = await response.json();

        this.departmentData = {
          labels: Object.keys(data.Department_Distribution),
          datasets: [{
            label: 'Department Distribution',
            data: Object.values(data.Department_Distribution),
            backgroundColor: [
              '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40'
            ]
          }]
        };
      } catch (err) {
        this.errorDept = err.message;
      } finally {
        this.loadingDept = false;
      }
    },
    async fetchMetricsData() {
      const token = localStorage.getItem('authToken'); 
      this.loadingBar = true;
      this.errorBar = null;
      try {
        const response = await fetch('http://localhost:5000/api/dashboard/metrics', {
          method: 'GET',
          headers:{
            'Authorization':`Bearer ${token}`,
            'Content-Type':'application/json'
          }
        });
        if (!response.ok) throw new Error('Failed to fetch metrics data');
        const data = await response.json();
        this.metricsData = data.Metrics;
      } catch (err) {
        this.errorBar = err.message;
      } finally {
        this.loadingBar = false;
      }
    },
    async fetchEmergencyIssues() {
      const token = localStorage.getItem("authToken");
      this.loadingEmerg = true;
      this.errorEmerg = null;
      try {
        const response = await fetch(
          'http://localhost:5000/api/dashboard/emergencyissues', {
            method: "GET",
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            }
          });
        if (!response.ok) throw new Error('Failed to fetch emergency issues');
        const data = await response.json();
        this.emergencyIssues = data;

        this.categoryOverview = data.map(item => ({
          category: item.Category,
          count: item.Count,
        }));
      } catch (err) {
        this.errorEmerg = err.message;
        this.categoryOverview = [];
      } finally {
        this.loadingEmerg = false;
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
    this.fetchPieChartData();
    this.fetchDepartmentData();
    this.fetchMetricsData();
    this.fetchEmergencyIssues();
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
          🔔 <span class="badge">{{ pendingStore.pendingCount }}</span>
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
          <!-- Charts Row -->
          <div class="charts-row">
            <div class="pie-chart-container">
              <h2>Overall Feedback</h2>
              <div v-if="loadingPie">Loading pie chart data...</div>
              <div v-else-if="errorPie" class="error-message">{{ errorPie }}</div>
              <PieChart v-else-if="pieChartData" :data="pieChartData" />
            </div>

            <div class="dept-chart-container">
              <h2>Department Distribution</h2>
              <div v-if="loadingDept">Loading department data...</div>
              <div v-else-if="errorDept" class="error-message">{{ errorDept }}</div>
              <DepartmentBarChart v-else-if="departmentData" :data="departmentData" />
            </div>
          </div>

          <div class="category-overview">
            <h2>Category Overview</h2>
            <div v-if="loadingEmerg">Loading categories...</div>
            <div v-else-if="errorEmerg" class="error-message">{{ errorEmerg }}</div>
            <ul v-else class="scrollable-list">
              <li v-for="(item, idx) in categoryOverview" :key="idx">
                {{ item.category }}: {{ item.count }}
              </li>
            </ul>
          </div>

          <button class="btn-view-details" @click="viewDetails">View Feedback Details</button>
        </section>

        <!-- Right half -->
        <section class="right-half">
          <div class="emergency-issues">
            <h2>Emergency Issues</h2>
            <div v-if="loadingEmerg">Loading emergency issues...</div>
            <div v-else-if="errorEmerg" class="error-message">{{ errorEmerg }}</div>
            <ul v-else>
              <li v-for="(issue, idx) in limitedEmergencyIssues" :key="idx" style="cursor: pointer; user-select:none;" @click="openModal(issue.Category, issue.Examples)">
                {{ issue.Category }} ({{ issue.Count }})
              </li>
            </ul>
          </div>

          <div class="bar-chart-container">
            <h2>Customer Metrics</h2>
            <div v-if="loadingBar">Loading metrics data...</div>
            <div v-else-if="errorBar" class="error-message">{{ errorBar }}</div>
            <BarChart v-else-if="metricsData" :data="metricsData" />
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

.pie-chart-container, .dept-chart-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.pie-chart-container > .chart-container,
.dept-chart-container > .chart-container {
  align-self: center;
  width: 100%;
  height: 250px;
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
.error-message {
  color: red;
  font-weight: 600;
  margin: 10px 0;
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

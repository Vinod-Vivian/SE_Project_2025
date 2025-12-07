<script>
import { notificationStore } from '@/notificationStore';
import { marked } from 'marked';

export default {
  name: 'ActionCentreView',
  setup() {
    const pendingStore = notificationStore();
    return { pendingStore };
  },
  data() {
    return {
      notifications: 0,
      loading: false,
      disableRouter: false,
      selectedDepartment: "",
      noDataFound: false,
      departmentDistribution: null,
      ticketsToBeRouted: [],
      feedbackSummaries: null
    };
  },
  computed: {
    submitDisabled() {
      return this.loading;
    },
    groupedByIntent() {
      if (this.selectedDepartment !== "") {
        return this.ticketsToBeRouted
          .filter(item => item.Department === this.selectedDepartment)
          .reduce((acc, item) => {
            if (!acc[item.Intent]) {
              acc[item.Intent] = [];
            }

            acc[item.Intent].push(item.Review);
            return acc;
          }, {});
      }
    }
  },
  created() {
    this.fetchIssues();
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
    renderSummary(summary) {
      return marked(summary || "");
    },
    async routeToDepartment() {
      this.disableRouter = true;
      if (this.selectedDepartment !== "") {
        const token = localStorage.getItem("authToken");

        try {
          const res = await fetch(
            `http://localhost:5000/api/mail/department`,
            {
              headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
              },
              method: "POST",
              body: JSON.stringify({
                departmentName: this.selectedDepartment
              })
            }
          )

          const data = await res.json();
          this.loading = false;
          if (data.message === "error") {
            this.noDataFound = true;
            this.loading = false;
            return;
          }
          
          alert(`Feedback Summaries successfully sent to ${this.selectedDepartment} Department!`);
        }
        catch(e) {
          console.log("Error in fetching issues. Traceback printed below...");
          console.log(e);
          this.loading = false;
        }
      
      }
      this.disableRouter = false;
    },
    async fetchIssues() {
      const token = localStorage.getItem("authToken");
      this.loading = true;
      try {
        const res = await fetch(
          `http://localhost:5000/api/action_center/routing`,
          {
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            },
            method: "GET"
          }
        )

        const data = await res.json();
        console.log("fetched data");
        console.log(data);
        this.loading = false;
        if (data.message) {
          this.noDataFound = true;
          return;
        }
        
        this.departmentDistribution = data.Department_Distribution;
        this.ticketsToBeRouted = data.Tickets_to_be_routed;
        this.feedbackSummaries = data.Feedback_Summaries;
        console.log(this.feedbackSummaries);
      }
      catch(e) {
        console.log("Error in fetching issues. Traceback printed below...");
        console.log(e);
        this.loading = false;
      }      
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
          🔔 <span class="badge">{{ pendingStore.pendingCount }}</span>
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
          <li><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li class="active"><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li>
        </ul>
      </nav>

      <!-- Action Centre Content -->
      <div class="content-area">
        <div class="action-centre">
          <div v-if="!this.loading" class="action-bar">
            <div class="form-container">
              <label for="dept-select">Select Department</label>
              <div class="select-wrapper">
                <select id="dept-select" v-model="selectedDepartment">
                  <option disabled value="">Select a Department</option>
                  <option v-for="(freq, department) in this.departmentDistribution"
                          :key="department"
                          :value="department">
                    {{ department }}
                  </option>
                </select>
              </div>
            </div>

            <button @click="routeToDepartment" class="action-btn" :disabled="disableRouter">
              Route to Department
            </button>
          </div>
          <!-- Form -->
          
          <!-- Issue Cards -->
          <div v-if="this.loading"><b>Loading feedbacks for departments...</b></div>
          <div v-else-if="!this.loading && !this.noDataFound" class="cards-grid">
            <div v-for="(intentData, intent) in this.feedbackSummaries[this.selectedDepartment]" :key="intent" class="issue-card">
              <h3>{{ intent }}</h3>
              <p v-html="renderSummary(intentData.summary)" class="summary-text"></p>
            </div>
          </div>
          <div v-else><b>No feedbacks found for "{{ selectedDepartment }}".</b></div>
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

/* MAIN LAYOUT */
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

/* ACTION CENTRE */
.content-area {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
}
.action-centre h2 {
  margin-bottom: 20px;
  color: #222;
  text-align: center;
}

/* GRID */
.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 20px;
}
.issue-card {
  background-color: #f9fbff;
  border: 1px solid #cfd9e8;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 5px rgba(0,0,0,0.05);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.issue-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
}
.issue-card h3 {
  margin-bottom: 10px;
  font-size: 1.1rem;
  color: #004aad;
}
.issue-card ul {
  margin: 0;
  padding-left: 18px;
}
.issue-card li {
  font-size: 0.9rem;
  color: #333;
  margin-bottom: 6px;
  line-height: 1.4;
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 10px 0;
  max-width: 100%;
}

.form-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 15px;
  margin-bottom: 30px;
  padding-top: 20px;
}

.form-container label {
  font-size: 1rem;
  font-weight: 700;
  color: #2c3e50;
  letter-spacing: 0.5px;
  margin-right: 20px;
}

.form-container .select-wrapper {
  position: relative;
  min-width: 250px;
}

.form-container select {
  width: 100%;
  appearance: none;
  background-color: white;
  border: 1px solid #e1e4e8;
  border-radius: 8px;
  padding: 12px 40px 12px 16px;
  font-size: 0.95rem;
  font-family: inherit;
  color: #444;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(0,0,0,0.05);
  transition: all 0.2s ease;
}

.form-container select:hover {
  border-color: #b0b8c1;
  box-shadow: 0 4px 8px rgba(0,0,0,0.08);
}

.form-container select:focus {
  outline: none;
  border-color: #4a90e2;
  box-shadow: 0 0 0 3px rgba(74, 144, 226, 0.15);
}

.form-container .select-wrapper::after {
  content: "";
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  width: 0;
  height: 0;
  border-left: 5px solid transparent;
  border-right: 5px solid transparent;
  border-top: 6px solid #666;
  pointer-events: none;
  transition: transform 0.2s;
}

.action-btn {
  background-color: #4a90e2;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 2px 5px rgba(74, 144, 226, 0.3);
  transition: background 0.2s transform 0.1s;
  white-space: nowrap;
}

.action-btn:hover {
  background-color: #357abd;
  transform: translateY(-1px);
}

.btn-blue {
  background-color: #007bff9e;
}

.btn-blue:hover {
  transform: scale(0.99);
  background-color: #0056b3;
}

.summary-text {
  white-space: pre-line;
}
</style>

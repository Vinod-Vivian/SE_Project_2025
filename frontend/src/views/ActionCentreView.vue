<script>
import { notificationStore } from '@/notificationStore';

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
      selectedBranch: "Delhi",
      selectedMode: "app",
      branchOptions: [
        {
          label: "Delhi",
          value: "Delhi"
        },
        {
          label: "Mumbai/Bombay",
          value: "Bombay"
        },
        {
          label: "Bangalore",
          value: "Bangalore"
        },
        {
          label: "Chennai/Madras",
          value: "Madras"
        }
      ],
      modeOptions: [
        {
          label: "app",
          value: "app"
        },
        {
          label: "branch",
          value: "branch"
        },
      ],
      noDataFound: false,
      issues: []
    };
  },
  computed: {
    submitDisabled() {
      return this.loading;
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
    async fetchIssues() {
      const token = localStorage.getItem("authToken");
      this.loading = true;
      try {
        const res = await fetch(
          `http://localhost:5000/api/action_center`,
          {
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            },
            method: "POST",
            body: JSON.stringify({
              branch: this.selectedBranch,
              mode: this.selectedMode
            })
          }
        )

        const data = await res.json();
        this.loading = false;
        if (data.message) {
          this.noDataFound = true;
          return;
        }
        
        this.issues = data.sort((a, b) => b.Count - a.Count);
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
          <!-- Form -->
           <div class="form-container">
              <form @submit.prevent="fetchIssues" class="form">
                  <label class="form-label">
                      <b>Select Branch  </b>
                      <select v-model="selectedBranch">
                        <option disabled value="">Select Branch</option>
                        <option v-for="branch in branchOptions"
                                :key="branch.value"
                                :value="branch.value">
                          {{ branch.label }}
                        </option>
                      </select>
                  </label>
                  <label class="form-label">
                      <b>Select Mode  </b>
                      <select v-model="selectedMode">
                        <option disabled value="">Select Mode</option>
                        <option v-for="mode in modeOptions"
                                :key="mode.value"
                                :value="mode.value">
                          {{ mode.label }}
                        </option>
                      </select>
                  </label>
                  <button class="action-btn btn-blue" type="submit" :disabled="submitDisabled">
                      {{ loading ? "Loading..." : "Fetch Issues" }}
                  </button>
              </form>
          </div>
          <!-- Issue Cards -->
          <div v-if="this.loading"><b>Loading Issues for branch "{{ selectedBranch }}" and mode "{{ selectedMode }}"...</b></div>
          <div v-else-if="!this.loading && !this.noDataFound" class="cards-grid">
            <div v-for="(issue, index) in issues" :key="index" class="issue-card">
              <h3>{{ issue.Category }} <b>({{ issue.Count }})</b></h3>
              <ul>
                <li v-for="(example, i) in issue.Examples" :key="i">
                  {{ example }}
                </li>
              </ul>
            </div>
          </div>
          <div v-else><b>No Issues found for branch "{{ selectedBranch }}" and mode "{{ selectedMode }}".</b></div>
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

.form-container {
    display: flex;
    justify-content: space-around;
    margin: 20px 0;
}

.form-label {
    margin-right: 20px;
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
}

.btn-blue:hover {
  transform: scale(0.99);
  background-color: #0056b3;
}
</style>

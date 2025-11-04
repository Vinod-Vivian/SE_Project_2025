<script>
export default {
  name: 'ActionCentreView',
  data() {
    return {
      notifications: 3, // dummy notification count
      categories: [
        {
          title: "Customer Service and Communication",
          examples: [
            "Staff behavior issues (some branches).",
            "Long wait times and repeated information requests.",
            "Lack of updates on policy and fee changes from the bank."
          ]
        },
        {
          title: "Loan Issues",
          examples: [
            "Unclear or unfair charges to loan terms and conditions.",
            "Issues with repayment schedules or EMI deductions.",
            "Lack of communication during loan approval process."
          ]
        },
        {
          title: "Transactions",
          examples: [
            "Unauthorized digital transactions reported by customers.",
            "Delay in fund transfers or processing errors.",
            "Failure in UPI or mobile transaction confirmations."
          ]
        },
        {
          title: "Account Openings/Closures",
          examples: [
            "Unnotified service charge deductions or maintenance fees.",
            "Paperwork delays during account closures.",
            "Unexpected inactive account penalties."
          ]
        },
        {
          title: "Digital Tech Issues",
          examples: [
            "Confusing IVR and customer support menu flow.",
            "Lack of self-service options for common issues.",
            "Poor experience using ATMs and mobile app glitches."
          ]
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
          <li><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li class="active"><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li>
        </ul>
      </nav>

      <!-- Action Centre Content -->
      <div class="content-area">
        <div class="action-centre">
         

          <!-- Category Cards -->
          <div class="cards-grid">
            <div v-for="(category, index) in categories" :key="index" class="issue-card">
              <h3>{{ category.title }}</h3>
              <ul>
                <li v-for="(example, i) in category.examples" :key="i">
                  {{ example }}
                </li>
              </ul>
            </div>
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
</style>

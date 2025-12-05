<script>
import AIResponseCard from './AIResponseCard.vue';

export default {
  name: 'AIResponsesView',
  components: {
    AIResponseCard
  },
  data() {
    return {
      notifications: 3, // dummy notification count
      feedbacks: [],
      categorySelected: "All",
      sentimentSelected: "All",
      modeSelected: "All",
      locationSelected: "All",
      sortingOrder: "ascending",
      loading: false
    };
  },
  computed: {
    categoryNames() {
      return this.feedbacks.map(obj => obj.Category)
    },
    sortedFeedbacks() {
      if (this.sortingOrder === "descending") {
        return this.feedbacks.sort((a, b) => {
          return new Date(b.Timestamp) - new Date(a.Timestamp);
        });
      } else {
        return this.feedbacks.sort((a, b) => {
          return new Date(a.Timestamp) - new Date(b.Timestamp);
        });
      }
    },
    filteredFeedbacks() {
      let feedbackArray = this.sortedFeedbacks;
      if (this.categorySelected !== "All") {
        feedbackArray = feedbackArray.filter(feedback => feedback.Category === this.categorySelected);
      }
      
      if (this.sentimentSelected !== "All") {
        feedbackArray = feedbackArray.filter(feedback => feedback.Sentiment === this.sentimentSelected);
      }

      if (this.modeSelected !== "All") {
        feedbackArray = feedbackArray.filter(feedback => feedback.Mode_Review === this.modeSelected);
      }

      if (this.locationSelected !== "All") {
        feedbackArray = feedbackArray.filter(feedback => feedback.Location === this.locationSelected);
      }

      return feedbackArray;
    }
  },
  created() {
    this.fetchFeedbacks();
  },
  methods: {
    logout() {
      localStorage.removeItem('authToken');
      localStorage.removeItem('userRole');
      this.$router.push('/');
    },
    viewNotifications() {
      alert('View notifications clicked (dummy)');
    },
    navigate(section) {
      this.$router.push({ name: section });
    },
    async fetchFeedbacks() {
      this.loading = true;
      try {
        const res = await fetch(
          `http://localhost:5000/api/feedback/list`,
          {
            method: "GET"
          }
        )

        const data = await res.json();
        this.feedbacks = data;
        this.loading = false;
      }
      catch(e) {
        console.log("Error in fetching feedbacks");
        console.log(e);
      }
    },
    resetFilter() {
      this.categorySelected = "All";
      this.sentimentSelected = "All";
      this.modeSelected = "All";
      this.locationSelected = "All";
      this.sortingOrder = "ascending";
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
        <p v-if="loading">Fetching feedbacks...</p>
        <div v-if="!loading" class="filter-container">
          <div  class="filter-item">
            <label for="category">
              <b>Filter by Category:</b>
            </label>
            <select id="category" v-model="categorySelected">
              <option selected value="All">All</option>
              <option v-for="(category, index) in categoryNames"
                      :key="index"
                      :value="category">
                {{ category }}
              </option>
            </select>
          </div>          

          <div class="filter-item">
            <label for="sentiment">
              <b>Sentiment:</b>
            </label>
            <select id="sentiment" v-model="sentimentSelected">
              <option selected value="All">All</option>
              <option value="+ve">Positive</option>
              <option value="-ve">Negative</option>
            </select>
          </div>

          <div class="filter-item">
            <label for="mode">
              <b>Mode of Review:</b>
            </label>
            <select id="mode" v-model="modeSelected">
              <option selected value="All">All</option>
              <option value="app">App</option>
              <option value="branch">Branch</option>
            </select>
          </div>

          <div class="filter-item">
            <label for="location">
              <b>Branch/Location:</b>
            </label>
            <select id="location" v-model="locationSelected">
              <option selected value="All">All</option>
              <option value="Delhi">Delhi</option>
              <option value="Bombay">Mumbai/Bombay</option>
              <option value="Bangalore">Bangalore</option>
              <option value="Madras">Chennai/Madras</option>
            </select>
          </div>

          <div class="filter-item">
            <label for="order">
              <b>Order by:</b>
            </label>
            <select id="order" v-model="sortingOrder">
              <option selected value="ascending">Oldest to Newest</option>
              <option value="descending">Newest to Oldest</option>
            </select>
          </div>

          <button class="action-btn btn-grey" @click="resetFilter">Reset Filters</button>
        </div>
        <AIResponseCard v-for="(item, index) in filteredFeedbacks" :key="index" :feedback="item" />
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

.filter-label {
  margin-right: 8px;
}

.filter-container {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 20px;
  align-items: center;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 10px;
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

.btn-grey {
  background-color: grey;
}

.btn-grey:hover {
  background-color: rgb(150, 149, 149);
  transform: scale(0.99);
}
</style>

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
          <li class="active"><a href="#" @click.prevent="navigate('feedback')">Feedback</a></li>
          <li><a href="#" @click.prevent="navigate('airesponses')">AI responses</a></li>
          <li><a href="#" @click.prevent="navigate('daterange')">Date Range</a></li>
          <li><a href="#" @click.prevent="navigate('actioncentre')">Action centre</a></li>
        </ul>
      </nav>

      <!-- Content area -->
      <div class="content-area feedback-content-area">
        <h2>Customer Feedback</h2>

        <!-- Filters -->
        <div class="filters">
          <label>
            Category:
            <select v-model="selectedCategory">
              <option value="">All</option>
              <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
            </select>
          </label>

          <label>
            Sentiment:
            <select v-model="selectedSentiment">
              <option value="">All</option>
              <option v-for="sent in sentiments" :key="sent" :value="sent">{{ sent }}</option>
            </select>
          </label>

          <label>
            From:
            <input type="date" v-model="dateFrom" />
          </label>

          <label>
            To:
            <input type="date" v-model="dateTo" />
          </label>
        </div>

        <!-- Feedback table -->
        <div class="feedback-table-container">
          <table class="feedback-table" v-if="!isFeedbackLoading">
            <thead>
              <tr>
                <th>TicketID</th>
                <th>Category</th>
                <th>Sentiment</th>
                <th>Date</th>
                <th>Feedback</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="(item, index) in filteredFeedback"
                :key="index"
                :class="rowClass(item.Sentiment)"
              >
                <td>
                  <a
                    href="#"
                    class="id-box"
                    @click.prevent="fetchAISuggestion(item.Review_Text, item.TicketID)"
                  >{{ item.TicketID }}</a>
                </td>
                <td>{{ item.Category }}</td>
                <td>{{ formatSentiment(item.Sentiment) }}</td>
                <td>{{ formatDate(item.Timestamp) }}</td>
                <td class="feedback-text">{{ item.Review_Text }}</td>
              </tr>
            </tbody>
          </table>
          <div v-else class="loading-text">Loading table...</div>

          <div v-if="!isFeedbackLoading && filteredFeedback.length === 0" class="no-results">
            No feedback found for selected filters.
          </div>
        </div>
        <h3 class="ai-insight-header">Click on the TicketID to generate AI insights</h3>

        <div class="ai-suggestion-box">
          <p v-if="isAILoading" class="loading-text">Loading AI insights...</p>
          <p v-else-if="currentSuggestion">{{ currentSuggestion }}</p>
          <p v-else>No feedback selected to provide insights</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { notificationStore } from '@/notificationStore';

export default {
  name: "FeedbackView",
  setup() {
    const pendingStore = notificationStore();
    return { pendingStore };
  },
  data() {
    return {
      notifications: 0,
      feedbackData: [],
      selectedCategory: "",
      selectedSentiment: "",
      dateFrom: "",
      dateTo: "",
      categories: [], // dynamically populated from fetched data
      sentiments: ["+ve", "-ve", "Neutral"],
      currentSuggestion: "", // Holds displayed AI suggestion text
      isFeedbackLoading: false,
      isAILoading: false,
    };
  },
  computed: {
    filteredFeedback() {
      return this.feedbackData.filter((item) => {
        // Only show unresolved feedback (ResolveStatus === false)
        if (item.ResolveStatus === true) return false;

        const matchCategory = this.selectedCategory
          ? item.Category === this.selectedCategory
          : true;
        const matchSentiment = this.selectedSentiment
          ? item.Sentiment === this.selectedSentiment
          : true;

        const date = new Date(item.Timestamp);
        const from = this.dateFrom ? new Date(this.dateFrom) : null;
        const to = this.dateTo ? new Date(this.dateTo) : null;

        const matchDateFrom = from ? date >= from : true;
        const matchDateTo = to ? date <= to : true;

        return matchCategory && matchSentiment && matchDateFrom && matchDateTo;
      });
    },
  },
  methods: {
    async fetchFeedbackData() {
      const token = localStorage.getItem('authToken');
      this.isFeedbackLoading = true;
      try {
        const response = await fetch(
          "http://localhost:5000/api/feedback/list", {
            method: "GET",
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            }
          }
        );
        const data = await response.json();
        // Use API data directly - no mapping needed since structure matches
        this.feedbackData = data;
        this.populateCategories();
      } catch (error) {
        console.error("Failed to load feedback data:", error);
      } finally {
        this.isFeedbackLoading = false;
      }
    },
    populateCategories() {
      // Extract distinct categories from UNRESOLVED feedback data only for filter dropdown
      const unresolvedFeedback = this.feedbackData.filter(item => item.ResolveStatus === false);
      const uniqueCats = new Set(unresolvedFeedback.map((item) => item.Category));
      this.categories = Array.from(uniqueCats);
    },
    logout() {
      localStorage.removeItem('authToken');
      localStorage.removeItem('userRole');
      this.$router.push("/");
    },
    viewNotifications() {
      this.$router.push('/feedback');
    },
    navigate(section) {
      this.$router.push({ name: section });
    },
    rowClass(sentiment) {
      if (sentiment === "+ve") return "positive-row";
      if (sentiment === "-ve") return "negative-row";
      if (sentiment === "Neutral") return "neutral-row";
      return "";
    },
    async fetchAISuggestion(reviewText, ticketID) {
      const token = localStorage.getItem("authToken");
      this.isAILoading = true;
      this.currentSuggestion = "";
      try {
        const response = await fetch("http://localhost:5000/api/recommender", {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": "application/json"
          },
          body: JSON.stringify({ 
            review_text: reviewText,
            ticketID: ticketID
          }),
        });
        const data = await response.json();
        // Display Recommended Action with the TicketID prefix
        this.currentSuggestion = `${ticketID} : ${data.Recommended_Action}`;
      } catch (error) {
        console.error("Failed to fetch AI suggestion:", error);
        this.currentSuggestion = `${ticketID} : Error fetching AI insights.`;
      } finally {
        this.isAILoading = false;
      }
    },
    formatDate(dateStr) {
      // Format date as YYYY-MM-DD or customized display
      return dateStr ? dateStr.split(" ")[0] : "";
    },
    formatSentiment(sentiment) {
      // Map API sentiment codes to user-friendly words if needed
      if (sentiment === "+ve") return "Positive";
      if (sentiment === "-ve") return "Negative";
      return sentiment; // Neutral or others
    },
  },
  mounted() {
    this.fetchFeedbackData();
  },
};
</script>

<style scoped>
/* Existing styles remain unchanged */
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
  box-shadow: 2px 0 5px rgba(0, 0, 0, 0.1);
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
  flex-direction: column;
}
.feedback-content-area {
  max-height: 100%;
}
.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
  align-items: center;
}
.filters label {
  font-weight: 600;
  display: flex;
  flex-direction: column;
  font-size: 0.9rem;
}
.filters select,
.filters input[type="date"] {
  padding: 6px;
  font-size: 1rem;
  border-radius: 4px;
  border: 1px solid #ccc;
}
.feedback-table-container {
  max-height: 220px; /* approx 4 rows height */
  overflow-y: auto;
  margin-bottom: 12px;
}
.feedback-table {
  width: 100%;
  border-collapse: collapse;
  font-family: Arial, sans-serif;
}
.feedback-table th,
.feedback-table td {
  border: 1px solid #ddd;
  padding: 8px;
  text-align: left;
}
.feedback-table th {
  background-color: #007bff;
  color: white;
  position: sticky;
  top: 0;
  z-index: 10;
}
.feedback-text {
  max-width: 450px;
  word-wrap: break-word;
}
.positive-row {
  background-color: #e6f9e8;
}
.negative-row {
  background-color: #f9e6e6;
}
.neutral-row {
  background-color: #f9f9f9;
}
button {
  background-color: #007bff;
  border: none;
  color: white;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.3s ease;
}
button:hover {
  background-color: #0056b3;
}
.suggestion {
  margin-top: 4px;
  font-style: italic;
  color: #444;
  max-width: 300px;
}
.no-results {
  margin-top: 20px;
  text-align: center;
  color: #888;
  font-style: italic;
}
.ai-suggestion-box {
  border: 1px solid #ccc;
  background-color: #fafafa;
  padding: 12px;
  font-style: italic;
  color: #444;
  border-radius: 4px;
  min-height: 60px;
}
.loading-text {
  color: #666;
  font-style: italic;
  padding: 10px;
  text-align: center;
}
a {
  cursor: pointer;
  color: #007bff;
  text-decoration: none;
}
.id-box {
  display: inline-block;
  padding: 6px 10px;
  border: 1px solid #007bff;
  border-radius: 4px;
  color: #007bff;
  font-weight: 600;
  cursor: pointer;
  text-align: center;
  min-width: 20px;
  user-select: none;
  transition: background-color 0.3s ease, color 0.3s ease;
}
.id-box:hover {
  background-color: #007bff;
  color: white;
}
.ai-insight-header {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 12px 0 6px 0;
  color: #333;
  position: static;
  background: transparent;
  border-bottom: none;
}
</style>

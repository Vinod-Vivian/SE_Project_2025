<script>
import { notificationStore } from '@/notificationStore';
import AIResponseCard from './AIResponseCard.vue';

export default {
  name: 'AIResponsesView',
  components: {
    AIResponseCard
  },
  setup() {
    const pendingStore = notificationStore();
    return { pendingStore };
  },
  data() {
    return {
      notifications: 0,
      openModal: false,
      templateResponse: "",
      feedbacks: [],
      tID: "",
      categorySelected: "All",
      sentimentSelected: "All",
      modeSelected: "All",
      locationSelected: "All",
      sortingOrder: "ascending",
      dateFrom: null,
      dateTo: null,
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
      } else if (this.sortingOrder === "ascending") {
        return this.feedbacks.sort((a, b) => {
          return new Date(a.Timestamp) - new Date(b.Timestamp);
        });
      } else if (this.sortingOrder === "custom") {
        const range_feedbacks = this.feedbacks.filter(feedback => {
          const feedbackDate = this.parseTimestamp(feedback.Timestamp);

          if (this.dateFrom) {
            const from = new Date(this.dateFrom);
            if (feedbackDate < from) return false;
          }

          if (this.dateTo) {
            const to = new Date(this.dateTo);
            if (feedbackDate > to) return false;
          }

          return true;
        });
        
        return range_feedbacks.sort((a, b) => {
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

      if (this.tID !== "") {
        feedbackArray = feedbackArray.filter(feedback => feedback.TicketID.toLowerCase() === this.tID.toLowerCase());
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
      this.$router.push('/feedback');
    },
    navigate(section) {
      this.$router.push({ name: section });
    },
    parseTimestamp(ts) {
      return new Date(ts.replace(" ", "T"));
    },
    showTemplate() {
      this.openModal = true;
    },
    closeModal() {
      this.openModal = false;
    },
    async bulkReply() {
      const feedbacksToReply = this.filteredFeedbacks;
      const closedBy = localStorage.getItem("userIdentifier");
      const body = JSON.stringify({
        "feedbacks": feedbacksToReply,
        "response": this.templateResponse,
        "closedBy": closedBy
      });

      const token = localStorage.getItem("authToken");

      const res = await fetch(
        `http://localhost:5000/api/mail/bulk_response`, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${token}`,
            "Content-Type": 'application/json'
          },
          body: body
        }
      )

      const data = await res.json();

      if (data.message === "success") {
        alert("All responses sent successfully!")
        this.fetchFeedbacks();
      } else {
        alert("Messages not sent due to backend issues! Contact IT.");
      }
      this.openModal = false;
      this.templateResponse = "";
      this.resetFilter();
    },
    async fetchFeedbacks() {
      const token = localStorage.getItem('authToken');
      this.loading = true;
      try {
        const res = await fetch(
          `http://localhost:5000/api/feedback/list`,
          {
            method: "GET",
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          }
        )

        const data = await res.json();
        this.feedbacks = data.filter(obj => obj.ResolveStatus === false);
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
      this.tID = "";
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
          🔔 <span class="badge">{{pendingStore.pendingCount }}</span>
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
        <p v-if="loading" style="color: grey;">Fetching feedbacks...</p>
        <!-- <div v-if="!loading" class="filter-container">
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
        </div> -->
        
        <div v-if="openModal" class="modal-backdrop" @click.self="closeModal">
          <div class="modal-content">
            <div class="modal-header">
              <h3>Edit and Confirm template email</h3>
            </div>

            <div class="modal-body response-text">
              <textarea
                v-model="templateResponse"
                rows="25"
                class="edit-textarea">
              </textarea>
            </div>

            <div class="modal-footer">
              <button class="btn-ghost" @click="closeModal">Cancel</button>
              <button class="btn-primary" @click="bulkReply">Yes, Bulk Reply</button>
            </div>
          </div>
        </div>

        <div v-if="!loading" class="filter-panel">
          <div class="filter-header">
            <h3 class="panel-title">Filter Feedbacks</h3>
            <button @click="resetFilter" class="btn-reset">Reset</button>
          </div>

          <div class="filter-grid">
            <div class="input-group span-2">
              <label>Category</label>
              <div class="select-wrapper">
                <select v-model="categorySelected">
                  <option selected value="All">All</option>
                  <option v-for="(category, index) in categoryNames"
                          :key="index"
                          :value="category">
                    {{ category }}
                  </option>
                </select>
              </div>
            </div>

            <div class="input-group span-2">
              <label>Search by Ticket ID</label>
              <div class="text-input-wrapper">
                <input type="text" v-model="tID" placeholder="Enter Ticket ID" />
              </div>
            </div>

            <div class="input-group">
              <label>Branch/Location</label>
              <div class="select-wrapper">
                <select v-model="locationSelected">
                  <option selected value="All">All</option>
                  <option value="Delhi">Delhi</option>
                  <option value="Bombay">Mumbai/Bombay</option>
                  <option value="Bangalore">Bangalore</option>
                  <option value="Madras">Chennai/Madras</option>
                </select>
              </div>
            </div>

            <div class="input-group">
              <label>Sentiment</label>
              <div class="select-wrapper">
                <select v-model="sentimentSelected">
                  <option selected value="All">All</option>
                  <option value="+ve">Positive</option>
                  <option value="-ve">Negative</option>
                </select>
              </div>
            </div>

            <div class="input-group">
              <label>Mode</label>
              <div class="select-wrapper">
                <select v-model="modeSelected">
                  <option selected value="All">All</option>
                  <option value="app">App</option>
                  <option value="branch">Branch</option>
                </select>
              </div>
            </div>

            <div class="input-group">
              <label>Sort Order</label>
              <div class="select-wrapper">
                <select id="order" v-model="sortingOrder">
                  <option selected value="ascending">Oldest to Newest</option>
                  <option value="descending">Newest to Oldest</option>
                  <option value="custom">Custom</option>
                </select>
              </div>
            </div>

            <div v-if="sortingOrder == 'custom'" class="input-group">
              <label>From</label>
              <div class="date-input-wrapper">
                <input type="date" v-model="dateFrom" />
              </div>
            </div>

            <div v-if="sortingOrder == 'custom'" class="input-group">
              <label>To</label>
              <div class="date-input-wrapper">
                <input type="date" v-model="dateTo" />
              </div>
            </div>
          </div>
          <div class="filter-footer">
            <button @click="showTemplate">Reply to Selected Feedbacks</button>
          </div>
        </div>

        <div v-if="filteredFeedbacks.length > 0" class="feedback-container">
          <AIResponseCard v-for="(item, index) in filteredFeedbacks" :key="index" :feedback="item" @refresh="fetchFeedbacks" />
        </div>

        <div v-if="filteredFeedbacks.length == 0 && !loading" class="feedback-container">
          <label style="color: grey;">No Feebacks/Complaints found</label>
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

.filter-panel {
  background: white;
  max-width: 800px;
  margin: 0 auto 30px auto;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border: 1px solid #eaeaea;
}

.filter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 10px;
}

.panel-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  color: #333;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.btn-reset {
  background: none;
  border: none;
  color: e74cc3c;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 4px;
  transition: background 0.2s;
}

.btn-reset:hover {
  background: #fff5f5;
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
}

.filter-footer {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
  margin-left: -20px;
  margin-right: -20px;
}

.filter-footer button {
  background-color: #4a90e2;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 10px 40px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  transition: backgroun-color 0.2s transform 0.1s;
  box-shadow: 0 2px 5px rgba(74, 144, 226, 0.3);
}

.filter-footer button:hover {
  background-color: #357abd;
  transform: translateY(-1px);
}

.filter-footer button:active {
  transform: translateY(0);
}

@media (max-width: 768px) {
  .filter-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 500px) {
  .filter-grid {
    grid-template-columns: 1fr;
  }
}

.span-2 {
  grid-column: span 2;
}

@media (max-width: 768px) {
  .span-2 {
    grid-column: span 1;
  }
}

.input-group label {
  display: block;
  font-size: 0.75rem;
  color: #888;
  font-weight: 600;
  margin-bottom: 6px;
  text-transform: uppercase;
}

.select-wrapper {
  position: relative;
}

select {
  width: 100%;
  padding: 10px 12px;
  font-size: 0.95rem;
  color: #333;
  background-color: #f8f9fa;
  border: 1px solid #e1e4e8;
  border-radius: 6px;
  cursor: pointer;
  appearance: none;
  outline: none;
  transition: all 0.2s;
}

select:focus {
  background-color: white;
  border-color: #4a90e2;
  box-shadow: 0 0 0 3px rgba(74, 144, 226, 0.1);
}

.select-wrapper::after {
  content: "▼";
  font-size: 0.7rem;
  color: #888;
  position: absolute;
  right: 15px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
}

input[type="date"] {
  width: 86%;
  padding: 10px 12px;
  font-size: 0.95rem;
  color: #333;
  background-color: #f8f9fa;
  border: 1px solid #e1e4e8;
  border-radius: 6px;
  cursor: pointer;
  appearance: none;
  outline: none;
  transition: all 0.2s;
}

input[type="date"]:focus {
  background-color: white;
  border-color: #4a90e2;
  box-shadow: 0 0 0 3px rgba(74, 144, 226, 0.1);
}

input[type="text"] {
  width: 93.5%;
  padding: 10px 12px;
  font-size: 0.95rem;
  color: #333;
  background-color: #f8f9fa;
  border: 1px solid #e1e4e8;
  border-radius: 6px;
  cursor: pointer;
  appearance: none;
  outline: none;
  transition: all 0.2s;
}

input[type="text"]:focus {
  background-color: white;
  border-color: #4a90e2;
  box-shadow: 0 0 0 3px rgba(74, 144, 226, 0.1);
}

date-input-wrapper {
  position: relative;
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

.feedback-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.response-text {
  color: #333;
  line-height: 1.5;
  margin-bottom: 15px;
  font-size: 1rem;
}

.edit-textarea {
  width: 97%;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-family: inherit;
  font-size: 1rem;
  resize: vertical;
  margin-bottom: 10px;
  background: white;
}

.edit-textarea:focus {
  outline: 2px solid #4a90e2;
  border-color: transparent;
}

.modal-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease-out;
}

.modal-content {
  background: white;
  width: 90%;
  max-width: 500px;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease-out;
}

.modal-header {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  font-size: 1.1rem;
  color: #333;
}

.modal-body {
  padding: 20px;
  color: #555;
  line-height: 1.5;
}

.modal-footer {
  padding: 15px 20px;
  background-color: #f8f9fa;
  border-top: 1px solid #f0f0f0;
  border-bottom-left-radius: 12px;
  border-bottom-right-radius: 12px;
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  
  to {
    opacity: 1;
  }
}

@keyframes slideUp {
  from {
    transform: translateY(20px);
    opacity: 0;
  }

  to {
    transform: translateY(0);
    opacity: 1;
  }
}

button {
  padding: 8px 16px;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  font-size: 0.9rem;
  transition: all 0.2s;
}

.btn-primary {
  background: #4a90e2;
  color: white;
}

.btn-primary:hover {
  background: #357abd;
}

.btn-ghost {
  background: transparent;
  color: #666;
}

.btn-ghost:hover {
  text-decoration: underline;
}
</style>

<template>

  <div :class="['feedback-card', 'sentiment', sentimentClass]">

    <div class="card-header">
      <h3 class="card-title">Feedback Detail</h3>
      <span class="timestamp">{{ feedback.TicketID }} | {{ feedback.Timestamp }}</span>
    </div>

    <div class="card-body">
      <p class="feedback-text">
        {{ feedback.Review_Text }}
      </p>
    </div>

    <div class="card-tags">
      <span :class="['tag', 'sentiment', sentimentClass]">{{ feedback.Sentiment === "+ve" ? "POSTIVE" : "NEGATIVE" }}</span>
      <span class="tag">Location/Branch</span>
      <span class="tag">{{ feedback.Location }}</span>
      <span class="tag">Mode</span>
      <span class="tag">{{ feedback.Mode_Review }}</span>
    </div>

    <div class="category-info">
      <small><strong>Category:</strong> {{ feedback.Category }}</small>
    </div>

    <div v-if="!aiResponse" class="card-footer">
      <button
        @click="generateResponse"
        class="ai-btn"
        :disabled="loading"
      >
        <span v-if="loading">Thinking...</span>
        <span v-else>Generate AI Response</span>
      </button>
    </div>

    <div v-else class="ai-section">
      <div class="ai-label">
        AI Suggestion
      </div>

      <div v-if="!editing" class="response-view">
        <p class="response-text">{{ aiResponse }}</p>

        <div class="button-row">
          <button @click="approve" class="btn-success">Approve & Send</button>
          <button @click="edit" class="btn-secondary">Edit</button>
          <button @click="reject" class="btn-danger">Reject</button>
        </div>
      </div>

      <div v-else class="response-edit">
        <textarea
          v-model="editableText"
          rows="3"
          class="edit-textarea">
        </textarea>

        <div class="button-row">
          <button @click="saveEdit" class="btn-primary">Save Changes</button>
          <button @click="cancelEdit" class="btn-ghost">Cancel</button>
        </div>
      </div>
    </div>

  </div>

    <!-- <div class="complaint-response-card">

        <div class="feedback">
          <h3 class="feedback-head">Feedback Detail</h3>
          
          <div class="feedback-content">
              <div class="feedback-content-text"><b>Feedback/complaint: </b>{{ feedback.Review_Text}}</div>
              <div class="feedback-content-category"><b>Category: </b>{{ feedback.Category }}</div>
              <div class="feedback-content-sentiment"><b>Sentiment: </b>{{ feedback.Sentiment === "+ve" ? "POSITIVE" : "NEGATIVE" }}</div>
              <div class="feedback-content-location"><b>Location: </b>{{ feedback.Location }}</div>
              <div class="feedback-content-mode"><b>Mode of Review: </b>{{ feedback.Mode_Review }}</div>
              <div class="feedback-content-timestamp"><b>Timestamp: </b>{{ feedback.Timestamp }}</div>
          </div>
        </div>
        <span v-if="loading">Generating...</span>
        <div v-if="responseGenerated" class="response">
          <h3 class="response-head">AI Generated Response:</h3>
          <div v-if="!editing" class="response-content">
              {{ aiResponse }}
          </div>

          <textarea v-if="editing" v-model="editableText"></textarea>
        </div>
        <div class="action-btns-array">
          <button v-if="!responseGenerated" class="action-btn btn-blue" :disabled="loading" @click="generateResponse">Generate AI Response</button>
          <button v-if="responseGenerated && !editing" class="action-btn btn-blue" @click="approve">Approve & Send</button>
          <button v-if="responseGenerated && !editing" class="action-btn btn-yel" @click="edit">Edit</button>
          <button v-if="responseGenerated && !editing" class="action-btn btn-red" @click="reject">Reject</button>
          <button v-if="responseGenerated && editing" class="action-btn btn-blue" @click="saveEdit">Save Edit</button>
          <button v-if="responseGenerated && editing" class="action-btn btn-red" @click="cancelEdit">Cancel</button>
        </div>
    </div> -->
</template>

<script>
export default {
  name: "AIResponseCard",
  props: {
    feedback: {type: Object, required: true}
  },
  data() {
    return {
      aiResponse: null,
      responseGenerated: false,
      editing: false,
      editableText: "",
      loading: false
    }
  },
  computed: {
    sentimentClass() {
      return this.feedback.Sentiment === "+ve" ? "positive" : "negative";
    }
  },
  methods: {
    async generateResponse() {
      const token = localStorage.getItem("authToken");
      this.loading = true;
      try {
        const res = await fetch(
          `http://localhost:5000/api/recommender`,
          {
            method: "POST",
            headers: {
              "Authorization": `Bearer ${token}`,
              "Content-Type": "application/json"
            },
            body:JSON.stringify({
              "ticketID": this.feedback.TicketID,
              "review_text": this.feedback.Review_Text
            })
          }
        )
        const data = await res.json();
        this.aiResponse = data.Empathy_Message;
        this.responseGenerated = true;
      } catch(e) {
        console.log("AI error", e);
      }
      this.loading = false;
    },
    async approve() {
      // To be modified
      const ticketID = this.feedback.TicketID;
      const closedBy = localStorage.getItem("userIdentifier");
      const approvedResponse = this.aiResponse;
      this.aiResponse = null;
      this.responseGenerated = false;

      const body = JSON.stringify({
        "ticketID": ticketID,
        "closedBy": closedBy,
        "response": approvedResponse
      })
      
      const token = localStorage.getItem("authToken");

      const res = await fetch(
        `http://localhost:5000/api/mail/response`, {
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
        alert("Response successfully sent!")
        this.$emit('refresh');
      } else {
        alert("Message not sent due to backend issues! Contact IT.");
      }
    },
    edit(){
      this.editableText = this.aiResponse;
      this.editing = true;
    },
    saveEdit() {
      this.aiResponse = this.editableText;
      this.editing = false;
    },
    cancelEdit() {
      this.editableText = "";
      this.editing = false;
    },
    reject() {
      this.aiResponse = null;
      this.responseGenerated = false;
    }
  }
}
</script>

<style scoped>
.complaint-response-card{
border: 3px solid black;
border-radius: 10px;
padding:10px;
}

.feedback {
  background-color: rgb(237, 226, 12);
}

.response {
  background-color: lightblue;
}

.feedback-head, .response-head {
  margin: 10px 0;
  text-align: center;
}

.feedback-content-text,
.feedback-content-category,
.feedback-content-sentiment,
.feedback-content-location,
.feedback-content-mode,
.feedback-content-timestamp {
  margin: 5px 0;
}

.feedback, .response {
  border: 1px solid black;
  border-radius: 8px;
  padding:5px;
}

.feedback, .response, .action-buttons {
  margin: 10px;
}

.action-btns-array{
  display: flex;
  justify-content: center;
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
  background-color: #0056b3;
  transform: scale(0.99);
}

.btn-yel {
  background-color: #f2f83480;
  color: black;
}

.btn-yel:hover {
  background-color: #dae02e;
  transform: scale(0.99);
}

.btn-red {
  background-color: #ff08008e;
}

.btn-red:hover {
  background-color: #ce0700;
  transform: scale(0.99);
}

.feedback-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 20px;
  max-width: 800px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.feedback-card.sentiment.negative {
  border-left: 5px solid #f5d8dc;
}

.feedback-card.sentiment.positive {
  border-left: 5px solid #d8f5dc;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  border-bottom: 1px solid #eee;
  padding-bottom: 10px;
}

.card-title {
  margin: 0;
  font-size: 1.1rem;
  color: #333;
}

.timestamp {
  font-size: 0.85rem;
  color: #888;
}

.feedback-text {
  font-size: 1.1rem;
  color: #2c3e50;
  font-style: italic;
  line-height: 1.5;
  margin-bottom: 15px;
}

.card-tags {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.tag {
  font-size: 0.75rem;
  text-transform: uppercase;
  padding: 4px 12px;
  border-radius: 12px;
  background-color: #f0f0f0;
  color: #555;
  font-weight: 600;
}

.tag.sentiment.negative {
  background-color: #ffebee;
  color: #c62828;
}

.tag.sentiment.positive {
  background-color: #ebffee;
  color: #28c665;
}

.category-info {
  font-size: 0.9rem;
  color: #666;
  margin-bottom: 20px;
}

.card-footer {
  text-align: right;
}

.ai-btn {
  background-color: #4a90e2;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: background 0.2s;
}

.ai-btn:hover {
  background-color: #357abd;
}

.ai-section {
  background-color: #f4f8fb;
  border-top: 1px solid #e1e8ed;
  padding: 20px;
  animation: fadeIn 0.3s ease-in-out;
}

.ai-label {
  font-size: 0.8rem;
  font-weight: 700;
  color: #4a90e2;
  text-transform: uppercase;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 6px;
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

.button-row {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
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

.btn-success {
  background: #2ecc71;
  color: white;
}

.btn-success:hover {
  background: #27ae60;
}

.btn-secondary {
  background: #e2e6ea;
  color: #444;
}

.btn-secondary:hover {
  background: #dbe0e5;
}

.btn-danger {
  background: #fff5f5;
  color: #e74c3c;
}

.btn-danger:hover {
  background: #feebeb;
}

.btn-ghost {
  background: transparent;
  color: #666;
}

.btn-ghost:hover {
  text-decoration: underline;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-5px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
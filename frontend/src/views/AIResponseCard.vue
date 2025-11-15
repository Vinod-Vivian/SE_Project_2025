<template>
    <div class="complaint-response-card">

        <div class="feedback">
          <h3 class="feedback-head">Feedback Detail:</h3>
          <div class="feedback-content">
              <div class="feedback-content-text"><b>Feedback/complaint: </b>{{ feedback.Review_Text}}</div>
              <div class="feedback-content-category"><b>Category: </b>{{ feedback.Category }}</div>
              <div class="feedback-content-sentiment"><b>Sentiment: </b>{{ feedback.Sentiment === "+ve" ? "POSITIVE" : "NEGATIVE" }}</div>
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
    </div>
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
  methods: {
    async generateResponse() {
      this.loading = true;
      try {
        const res = await fetch(
          `http://localhost:5000/api/recommender`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json"
            },
            body:JSON.stringify({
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
    approve() {
      // To be modified
      this.aiResponse = null;
      this.responseGenerated = false;
      alert("Message sent to customer email");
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
  margin: 5px 0;
}

.feedback-content-text, .feedback-content-category, .feedback-content-sentiment {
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
  border: 2px solid #007bff;
}

.btn-blue:hover {
  background-color: #0056b3;
  border: none;
}

.btn-yel {
  background-color: #f2f83480;
  border: 2px solid #f2f834;
  color: black;
}

.btn-yel:hover {
  background-color: #dae02e;
  border: none;
}

.btn-red {
  background-color: #ff08008e;
  border: 2px solid #ff0800;
}

.btn-red:hover {
  background-color: #ce0700;
  border: none;
}
</style>
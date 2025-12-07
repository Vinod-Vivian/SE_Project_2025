<script>
import { notificationStore } from '@/notificationStore';

export default {
  name: 'LoginView',
  data() {
    return {
      userIdentifier: '',
      password: '',
      showITSupport: false
    };
  },
  methods: {
    async login() {
      if (!this.userIdentifier || !this.password) {
        alert('Please enter both email/employee code and password');
        return;
      }

      try {
        const response = await fetch('http://localhost:5000/api/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            userIdentifier: this.userIdentifier,
            password: this.password
          })
        });

        if (!response.ok) {
          const err = await response.json();
          throw new Error(err.message || 'Login failed');
        }

        const { token, role, userIdentifier } = await response.json();

        // Store auth info
        localStorage.setItem('userIdentifier', userIdentifier || this.userIdentifier);
        localStorage.setItem('authToken', token);
        localStorage.setItem('userRole', role);

        // Role-based redirect
        if (role === 'admin') {
          const token = localStorage.getItem("authToken");
          const store = notificationStore();
          const response = await fetch(
            `http://localhost:5000/api/feedback/list`,
            {
              method: "GET",
              headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
              }
            }
          )
          const data = await response.json();
          store.setPending(data);
          this.$router.push({ name: 'dashboard' });
        } else if (role === 'analyst') {
          this.$router.push({ name: 'dashboard2' });
        } else {
          alert('Unknown role. Contact IT support.');
        }
      } catch (error) {
        alert(error.message);
      }
    },
    toggleITSupport() {
      this.showITSupport = !this.showITSupport;
    }
  }
};
</script>

<template>
  <div class="login-container">
    <header class="login-header">
      <h1>Insightify</h1>
      <p class="tagline">AI-powered feedback analysis system</p>
    </header>
    <div class="login-form">
      <input
        v-model="userIdentifier"
        placeholder="Email ID or Employee Code"
        type="text"
        autocomplete="username"
      />
      <input
        v-model="password"
        placeholder="Password"
        type="password"
        autocomplete="current-password"
      />
      <button @click="login">Login</button>
      <div class="forgot-password-note">
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Forgot Password? &nbsp;
        <a href="#" @click.prevent="toggleITSupport" class="it-support-link">
          Contact IT Support
        </a>
      </div>
      <div v-if="showITSupport" class="it-support-details">
        <div>Email: itsupport@insightify.com</div>
        <div>Phone: +919876543210</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px 20px;
  font-family: Arial, sans-serif;
  height: 100vh;
  justify-content: center;
  background: #f9f9f9;
}
.login-header {
  text-align: center;
  margin-bottom: 30px;
}
.login-header h1 {
  font-size: 3rem;
  margin: 0;
  color: #007bff;
}
.tagline {
  font-size: 1.1rem;
  color: #555;
  margin-top: 6px;
}
.login-form {
  display: flex;
  flex-direction: column;
  width: 320px;
  gap: 15px;
}
.login-form input {
  padding: 10px 12px;
  font-size: 1rem;
  border: 1px solid #ccc;
  border-radius: 5px;
}
.login-form button {
  background-color: #007bff;
  border: none;
  padding: 12px 0;
  color: white;
  font-weight: 600;
  border-radius: 5px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}
.login-form button:hover {
  background-color: #0056b3;
}
.forgot-password-note {
  margin-top: 10px;
  font-size: 0.85rem;
  color: #455;
}
.it-support-link {
  color: #007bff;
  text-decoration: underline;
  cursor: pointer;
  margin-left: 6px;
}
.it-support-details {
  margin-top: 8px;
  padding: 8px;
  background: #eef4fa;
  border: 1px solid #b3d7fa;
  border-radius: 4px;
  font-size: 0.9rem;
  color: #222;
}
</style>

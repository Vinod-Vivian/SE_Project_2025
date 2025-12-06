<template>
    <div class="dashboard">
        <div class="card-title-container">
            <p> <b>{{ title }} Metrics</b> </p>
        </div>
        <div class="date-form-container">
            <form @submit.prevent="getMetrics" class="date-form">
                <label class="form-label">
                    <b>From  </b>
                    <input type="date" v-model="dateFrom" :max="today" />
                </label>
                <label class="form-label">
                    <b>To  </b>
                    <input type="date" v-model="dateTo" :max="today" />
                </label>
                <button class="action-btn btn-blue" type="submit" :disabled="submitDisabled">
                    {{ loading ? "Loading..." : "Fetch Metrics" }}
                </button>
            </form>
        </div>
        <div v-if="displayContentReady" class="metrics-layout">
            <div v-if="feedbackVolume" class="metrics-grid">
                <div class="card">
                    <div class="title">Feedback Volume</div>
                    <div class="content enlarge">{{ feedbackVolume }}</div>
                </div>
                <!-- <div class="card">
                    <div class="title">Sentiment Change</div>
                    <div class="content">{{ summary.sentiment_change }}%</div>
                </div>
                <div class="card">
                    <div class="title">Volatility</div>
                    <div class="content">{{ summary.volatility }}%</div>
                </div> -->
                <div class="card">
                    <div class="title">Top 3 Complaints</div>
                    <div class="content">
                        <ul v-for="(issue, index) in trendingIssues" :key="index">
                            <li>{{ issue.Category }} (<b><em>{{ issue.Count }} complaints</em></b>)</li>
                        </ul>
                    </div>
                </div>
                <div class="card">
                    <div class="title">Active Branches</div>
                    <div class="content">
                        <ul v-for="(branch, index) in activeBranchesSorted" :key="index">
                            <li>{{ branch }} (<b><em>{{activeBranches[branch]}} feedbacks</em></b>)</li>
                        </ul>
                    </div>
                </div>
                <div class="card">
                    <div class="title">Number of Complaints/Feedback per Mode</div>
                    <div class="content">
                        <ul v-for="(product, index) in activeProductsSorted" :key="index">
                            <li>{{ product }} (<b><em>{{ activeProducts[product] }} feedbacks</em></b>)</li>
                        </ul>
                    </div>
                </div>
            </div>
            <div v-else>No data for the provided range!</div>
            <div v-if="feedbackVolume > 0" class="line-chart-container">
                <canvas ref="sentimentChart" height="140"></canvas>
            </div>
        </div>
    </div>
</template>
<script>
import { Chart } from 'chart.js/auto';

export default {
    name: "MetricCard",
    props: {
        period: {type: String, required: true, default: "week"},
        title: {type: String, required: true, default: "Weekly"}
    },
    data() {
        return {
            displayContentReady: false,
            loading: false,
            dateFrom: null,
            dateTo: null,
            feedbackVolume: 0,
            activeBranches: {},
            activeProducts: {},
            sentimentTrend: [],
            trendingIssues: [],
            // pctChange: 0.0,
            // volatility: 0.0,
            chart: null
        }
    },
    mounted() {
        this.setInitialDates();
        this.getMetrics();
        
    },
    computed: {
        today() {
            const d = new Date();
            const yyyy = d.getFullYear();
            const mm = String(d.getMonth() + 1).padStart(2, "0");
            const dd = String(d.getDate()).padStart(2, "0")
            return `${dd}-${mm}-${yyyy}`;
        },

        isRangeValid() {
            if (!this.dateFrom || !this.dateTo) return false;
            return this.dateFrom <= this.dateTo;
        },

        validationMessage() {
            if (!this.isRangeValid) return "Invalid date range selection."
        },
        submitDisabled() {
            return this.loading || !this.isRangeValid;
        },
        activeBranchesSorted() {
            const sortedBranches = Object.entries(this.activeBranches).sort((a, b) => b[1] - a[1]).map(entry => entry[0]);
            return sortedBranches;
        },
        activeProductsSorted() {
            const sortedProducts = Object.entries(this.activeProducts).sort((a, b) => b[1] - a[1]).map(entry => entry[0]);
            return sortedProducts;
        }
    },
    watch: {
        sentimentTrend() {
            this.$nextTick(() => {
                this.renderChart();
            });            
        }
    },
    methods: {
        setInitialDates() {
            const today = new Date();

            if (this.period === "week") {
                const lastWeek = new Date();
                lastWeek.setDate(today.getDate() - 7);

                this.dateFrom = lastWeek.toISOString().slice(0, 10);
            }

            else if (this.period === "month") {
                const lastMonth = new Date();
                lastMonth.setMonth(today.getMonth() - 1);

                this.dateFrom = lastMonth.toISOString().slice(0, 10);
            }

            else if (this.period === "year") {
                const lastYear = new Date();
                lastYear.setFullYear(today.getFullYear() - 1);

                this.dateFrom = lastYear.toISOString().slice(0, 10)
            }

            this.dateTo = today.toISOString().slice(0, 10);
        },
        async getMetrics() {
            const token = localStorage.getItem("authToken");
            this.loading = true;
            const res = await fetch(
                `http://localhost:5000/api/datequery`,
                {
                    headers: {
                        "Authorization": `Bearer ${token}`,
                        "Content-Type": "application/json"
                    },
                    method: "POST",
                    body: JSON.stringify({
                        period: this.period,
                        start_date: this.dateFrom,
                        end_date: this.dateTo
                    })
                }
            )

            const data = await res.json()
            if (!("message" in data)) {
                this.feedbackVolume = data.Volume;
                this.activeBranches = data.Most_Active_Branches;
                this.activeProducts = data.Most_Active_Products;
                this.sentimentTrend = data.Sentiment_Trend;
                this.trendingIssues = data.Top_Trending_Issues;
            }

            // computePctChange();
            // computeVolatility();

            this.loading = false;
            this.displayContentReady = true;
        },

        renderChart() {
            const canvas = this.$refs.sentimentChart;

            if (!canvas) {
                console.warn("Canvas not rendered yet");
                return;
            }

            if (this.chart) this.chart.destroy();
            const ctx = canvas.getContext("2d");

            const labels = this.sentimentTrend.map(p => p.Timestamp);
            const positive = this.sentimentTrend.map(p => p["+ve"]);
            const negative = this.sentimentTrend.map(p => p["-ve"]);

            this.chart = new Chart(ctx, {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        {
                            label: "Positive Sentiment",
                            data: positive,
                            borderWidth: 2,
                            fill: true,
                            borderColor: "green",
                            tension: 0.2
                        },
                        {
                            label: "Negative Sentiment",
                            data: negative,
                            borderWidth: 2,
                            fill: true,
                            borderColor: "red",
                            tension: 0.2
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: 'Sentiment Trend'
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Date'
                            }
                        },
                        y: { 
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: 'Counts'
                            }
                        }
                    }
                }
            });
        }
    }
}
</script>
<style scoped>

.dashboard {
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.07);
  display: flex;
  flex-direction: column;
  flex: 1;
  justify-content: space-between;
}

.card-title-container {
  display: flex;
  justify-content: center;
  margin-bottom: 12px;
  font-size: 24px;
}

.date-form-container {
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

.metrics-layout {
  margin: 6px 0;
  /* font-weight: 100; */
  display: flex;
  /* grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); */
  flex-direction: column;
  gap: 20px;
  padding: 20px;
  align-items: stretch;
}

.metrics-grid {
  margin: 6px 0;
  /* font-weight: 100; */
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  padding: 20px;
  align-items: stretch;
}

.card {
  border: 2px solid black;
  border-radius: 12px;
  padding: 15px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 10px;
  background-color: #fafafa;
  min-height: 200px;
}

.title {
  font-weight: bold;
  font-size: 1.1rem;
  margin-bottom: 10px;
}

.content {
  font-size: 1rem;
}

.enlarge {
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 50px;
    height: 70%;
}

.line-chart-container {
    height: 400px;
}

</style>
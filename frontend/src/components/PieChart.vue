<template>
  <div class="chart-container">
    <Pie v-if="chartData" :data="chartData" :options="chartOptions" />
  </div>
</template>

<script>
import { Pie } from 'vue-chartjs'
import { Chart, ArcElement, Tooltip, Legend } from 'chart.js'

Chart.register(ArcElement, Tooltip, Legend)

export default {
  name: 'PieChart',
  components: { Pie },
  data() {
    return {
      chartData: {
        labels: ['Neutral', 'Positive', 'Negative'],
        datasets: [{
          label: 'Feedback',
          backgroundColor: ['#f0ad4e', '#5cb85c', '#d9534f'],
          data: [40, 35, 25]
        }]
      },
      chartOptions: {
        responsive: true,
        maintainAspectRatio: false, // allow resizing via CSS
        plugins: {
          legend: { position: 'bottom',
                    labels: {
                        boxWidth: 30,
                        padding: 20
                    }
           },
          tooltip: { enabled: true }
        },
        layout: {
          padding: {right: 5}
        }
      }
    }
  }
}
</script>

<style scoped>
.chart-container {
  width: 350px;
  height: 250px;
}
</style>

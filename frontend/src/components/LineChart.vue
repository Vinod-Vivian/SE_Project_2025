<template>
  <div class="line-chart-wrapper">
    <Line v-if="chartData" :data="chartData" :options="chartOptions" />
  </div></template>

<script>
import { Line } from 'vue-chartjs'
import { Chart, LineElement, PointElement, LinearScale, Title, CategoryScale, Tooltip, Legend } from 'chart.js'

Chart.register(LineElement, PointElement, LinearScale, Title, CategoryScale, Tooltip, Legend)

export default {
  name: 'LineChart',
  components: { Line },
  data() {
    return {
      chartData: {
        labels: ['May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct'], // Last 6 months
        datasets: [
          {
            label: 'Net Promoter Score',
            data: [65, 70, 68, 72, 75, 78], // Example real data values
            fill: false,
            borderColor: '#2196F3',
            backgroundColor: '#2196F3',
            tension: 0.2,
            pointRadius: 5,
            pointHoverRadius: 7,
          }
        ]
      },
      chartOptions: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'top'
          },
          tooltip: {
            enabled: true,
          },
          title: {
            display: true,
            text: 'Net Promoter Score (NPS) Over Last 6 Months',
            font: {
              size: 16,
              weight: 'bold'
            }
          }
        },
        scales: {
          y: {
            min: 0,
            max: 100,
            title: {
              display: true,
              text: 'NPS Score'
            }
          },
          x: {
            title: {
              display: true,
              text: 'Month'
            }
          }
        }
      }
    }
  }
}
</script>

<style scoped>
.line-chart-wrapper {
  height: 250px; /* Fixed height to control vertical size */
  width: 100%;   /* Full width of parent */
}
</style>

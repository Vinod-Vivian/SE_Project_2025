<!-- components/ResolutionBarChart.vue -->
<template>
  <div class="chart-wrapper">
    <Bar :data="data" :options="chartOptions" />
  </div>
</template>

<script>
import { Bar } from 'vue-chartjs'
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale } from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale)

export default {
  name: 'ResolutionBarChart',
  components: { Bar },
  props: ['data'],
  data() {
    return {
      chartOptions: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'bottom',
            labels: {
              font: { size: 10 },
              boxWidth: 12,
              padding: 10
            }
          }
        },
        scales: {
          x: {
            ticks: { display: true }
          }
        }
      }
    }
  }
}
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  height: 100%;
  min-height: 250px;
  max-height: 250px;
}
</style>

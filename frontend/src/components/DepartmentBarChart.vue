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
  name: 'DepartmentBarChart',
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
              usePointStyle: true,
              padding: 15,
              font: {
                size: 9
              },
              generateLabels: function(chart) {
                // Show each department name with its color
                const data = chart.data;
                if (data.labels && data.datasets.length) {
                  return data.labels.map((label, i) => ({
                    text: label,                    // Department name
                    fillStyle: data.datasets[0].backgroundColor[i],
                    strokeStyle: 'white',
                    lineWidth: 2,
                    pointStyle: 'circle',
                    index: i
                  }));
                }
                return [];
              }
            }
          }
        },
        scales: {
          x: {
            ticks: {
              display: false,
            }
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

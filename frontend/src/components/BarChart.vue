<template>
  <div class="bar-chart-wrapper">
    <Bar v-if="chartData" :data="chartData" :options="chartOptions" />
  </div>
</template>

<script>
import { Bar } from 'vue-chartjs'
import { Chart, BarElement, CategoryScale, LinearScale, Title, Tooltip, Legend } from 'chart.js'

Chart.register(BarElement, CategoryScale, LinearScale, Title, Tooltip, Legend)

export default {
  name: 'BarChart',
  components: { Bar },
  props: {
    data: {
      type: Object,
      required: true,
    }
  },
  data() {
    return {
      chartData: null,
      chartOptions: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'top',
          },
          tooltip: {
            enabled: true,
          },
          title: {
            display: true,
            text: 'Customer Metrics',
            font: {
              size: 16,
              weight: 'bold',
            },
          },
        },
        scales: {
          y: {
            min: 0,  // default, will be overridden dynamically
            max: 100, // default, will be overridden dynamically
            title: {
              display: true,
              text: 'Value (%)',
            },
          },
          x: {
            title: {
              display: true,
              text: 'Metric',
            },
          },
        },
      },
    }
  },
  watch: {
    data: {
      deep: true,
      immediate: true,
      handler(newMetrics) {
        if (newMetrics) {
          this.setChartData(newMetrics);
        }
      }
    }
  },
  methods: {
    setChartData(metrics) {
      const values = Object.values(metrics);
      const yMin = Math.min(0, ...values); // accommodate negative values if any
      const yMax = Math.max(100, ...values); // at least 100 max scale

      this.chartData = {
        labels: Object.keys(metrics),
        datasets: [
          {
            label: 'Metric Value',
            data: values,
            backgroundColor: '#86B987'
          }
        ]
      };

      // Update the scales dynamically for proper rendering
      this.chartOptions = {
        ...this.chartOptions,
        scales: {
          y: {
            min: yMin,
            max: yMax,
            title: {
              display: true,
              text: 'Value (%)',
            },
          },
          x: this.chartOptions.scales.x
        }
      };
    }
  }
}
</script>

<style scoped>
.bar-chart-wrapper {
  height: 250px;
  width: 100%;
}
</style>

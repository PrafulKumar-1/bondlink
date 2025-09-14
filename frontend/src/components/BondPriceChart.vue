<template>
  <Line :data="chartData" :options="chartOptions" />
</template>

<script setup>
import { computed } from 'vue';
import { Line } from 'vue-chartjs';
import { Chart as ChartJS, Title, Tooltip, Legend, LineElement, CategoryScale, LinearScale, PointElement, TimeScale } from 'chart.js';
// No TimeScale adapter needed if dates are just labels

ChartJS.register(Title, Tooltip, Legend, LineElement, CategoryScale, LinearScale, PointElement);

const props = defineProps({
  priceHistory: {
    type: Array,
    required: true,
  },
});

const chartData = computed(() => ({
  labels: props.priceHistory.map(p => new Date(p.price_date).toLocaleDateString()),
  datasets: [
    {
      label: 'AI Predicted Price',
      backgroundColor: 'rgba(26, 35, 126, 0.2)',
      borderColor: '#1A237E',
      data: props.priceHistory.map(p => p.predicted_price),
      tension: 0.1,
      fill: true,
    },
  ],
}));

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    y: {
      beginAtZero: false
    }
  }
};
</script>
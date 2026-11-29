<script setup lang="ts">
import {
  CategoryScale,
  Chart as ChartJS,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
  type ChartOptions,
} from 'chart.js'
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import { formatSets, formatWeight } from '@/lib/format'
import type { ExerciseKind, HistoryPoint } from '@/types'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip)
ChartJS.defaults.font.family = getComputedStyle(document.body).fontFamily

const props = defineProps<{ points: HistoryPoint[]; kind: ExerciseKind }>()

/** Strength charts the heaviest set; cardio charts the total time of the day. */
const metric = computed(() =>
  props.kind === 'cardio'
    ? { label: 'Tempo total', unit: 'min', value: (point: HistoryPoint) => point.minutes }
    : { label: 'Carga máx.', unit: 'kg', value: (point: HistoryPoint) => point.max_weight_kg },
)

// Chart.js paints on canvas, so it reads the theme tokens instead of using CSS classes.
// Read when the chart mounts, so a theme chosen in Ajustes is picked up.
const token = (name: string) => getComputedStyle(document.documentElement).getPropertyValue(name).trim()
const SERIES_COLOR = token('--c-accent')
const SURFACE = token('--c-surface')
const MUTED_TEXT = token('--c-subtle')
const GRID = token('--c-line')
const TOOLTIP_BG = token('--c-fg')
const TOOLTIP_FG = token('--c-bg')

const data = computed(() => ({
  labels: props.points.map((point) => formatDate(point.date)),
  datasets: [
    {
      label: metric.value.label,
      data: props.points.map(metric.value.value),
      borderColor: SERIES_COLOR,
      backgroundColor: SERIES_COLOR,
      borderWidth: 2,
      pointRadius: 4,
      pointHoverRadius: 6,
      pointBorderColor: SURFACE,
      pointBorderWidth: 2,
      pointHitRadius: 16,
      tension: 0,
    },
  ],
}))

const options = computed<ChartOptions<'line'>>(() => ({
  responsive: true,
  maintainAspectRatio: false,
  interaction: { mode: 'index', intersect: false },
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: TOOLTIP_BG,
      titleColor: TOOLTIP_FG,
      bodyColor: TOOLTIP_FG,
      displayColors: false,
      callbacks: {
        label: (item) => {
          const point = props.points[item.dataIndex]
          return [`${formatWeight(metric.value.value(point))} ${metric.value.unit}`, formatSets(point.sets, props.kind)]
        },
      },
    },
  },
  scales: {
    x: { grid: { display: false }, ticks: { color: MUTED_TEXT, maxRotation: 0, autoSkipPadding: 12 } },
    y: {
      grid: { color: GRID },
      border: { display: false },
      ticks: { color: MUTED_TEXT, callback: (value) => `${value} ${metric.value.unit}` },
    },
  },
}))

function formatDate(isoDate: string) {
  const [year, month, day] = isoDate.split('-')
  return `${day}/${month}/${year.slice(2)}`
}
</script>

<template>
  <div class="h-56">
    <Line :data="data" :options="options" :aria-label="`Evolução: ${metric.label.toLowerCase()}`" role="img" />
  </div>
</template>

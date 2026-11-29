import { defineStore } from 'pinia'
import { ref, watch, type Ref } from 'vue'
import { applyTheme, THEME_KEY, type ThemePreference } from '@/lib/theme'
import { UNDO_WINDOW_MS } from './routine'

interface Toast {
  id: number
  message: string
  actionLabel?: string
  action?: () => void
}

const STEP_KEY = 'weightStep'
const GOAL_KEY = 'weeklyGoal'
const REST_KEY = 'defaultRest'
/** Rest used when an exercise has no rest time of its own, until the user picks another. */
export const DEFAULT_REST_SECONDS = 90
export const DEFAULT_WEEKLY_GOAL = 3

export const useUiStore = defineStore('ui', () => {
  const toast = ref<Toast | null>(null)
  // Preferences live on this device only, like the weight step always did.
  const weightStep = persisted(STEP_KEY, ref(readNumber(STEP_KEY, 2.5)))
  const weeklyGoal = persisted(GOAL_KEY, ref(readNumber(GOAL_KEY, DEFAULT_WEEKLY_GOAL)))
  const defaultRest = persisted(REST_KEY, ref(readNumber(REST_KEY, DEFAULT_REST_SECONDS)))
  const theme = persisted(THEME_KEY, ref(readTheme()))
  watch(theme, applyTheme, { immediate: true })
  let timer: ReturnType<typeof setTimeout> | undefined

  function showToast(message: string, actionLabel?: string, action?: () => void) {
    clearTimeout(timer)
    toast.value = { id: Date.now(), message, actionLabel, action }
    timer = setTimeout(() => (toast.value = null), UNDO_WINDOW_MS)
  }

  function runToastAction() {
    toast.value?.action?.()
    toast.value = null
  }

  return { toast, weightStep, weeklyGoal, defaultRest, theme, showToast, runToastAction }
})

function persisted<T extends string | number>(key: string, value: Ref<T>) {
  watch(value, (next) => {
    try {
      localStorage.setItem(key, String(next))
    } catch {
      /* storage unavailable: keep the value for this session only */
    }
  })
  return value
}

function readTheme(): ThemePreference {
  try {
    const value = localStorage.getItem(THEME_KEY)
    return value === 'light' || value === 'dark' ? value : 'system'
  } catch {
    return 'system'
  }
}

function readNumber(key: string, fallback: number) {
  try {
    const value = Number(localStorage.getItem(key))
    return value > 0 ? value : fallback
  } catch {
    return fallback
  }
}

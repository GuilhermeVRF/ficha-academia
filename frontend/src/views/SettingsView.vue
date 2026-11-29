<script setup lang="ts">
import { ref } from 'vue'
import { ApiError, request } from '@/lib/api'
import { flush } from '@/lib/outbox'
import { useHistoryStore } from '@/stores/history'
import { useRoutineStore } from '@/stores/routine'
import { THEME_OPTIONS } from '@/lib/theme'
import { useUiStore } from '@/stores/ui'

const WEIGHT_STEPS = [0.5, 1, 1.25, 2, 2.5, 5]
const REST_PRESETS = [30, 60, 90, 120, 180]
const MAX_WEEKLY_GOAL = 7

// Stroke icons in the same 24×24 style as the bottom navigation.
const ICONS = {
  treino: 'M6 8v8M18 8v8M3 10v4M21 10v4M6 12h12',
  aparencia: 'M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z',
  dados: 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6',
  exportar: 'M12 3v12M7 10l5 5 5-5M5 21h14',
  restaurar: 'M12 21V9M7 14l5-5 5 5M5 3h14',
} as const

const history = useHistoryStore()
const routine = useRoutineStore()
const ui = useUiStore()
const fileInput = ref<HTMLInputElement>()

async function exportBackup() {
  try {
    await flush()
    const backup = await request('GET', '/export')
    const blob = new Blob([JSON.stringify(backup, null, 2)], { type: 'application/json' })
    const link = document.createElement('a')
    link.href = URL.createObjectURL(blob)
    link.download = `ficha-${new Date().toLocaleDateString('sv-SE')}.json`
    link.click()
    URL.revokeObjectURL(link.href)
  } catch {
    ui.showToast('Não foi possível exportar (sem conexão?)')
  }
}

async function importBackup(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  if (!confirm('Restaurar o backup vai SUBSTITUIR suas fichas e treinos atuais. Continuar?')) return
  try {
    await request('POST', '/import-json', JSON.parse(await file.text()))
    await routine.refresh()
    history.reset()
    await history.init()
    ui.showToast('Backup restaurado')
  } catch (failure) {
    ui.showToast(failure instanceof ApiError ? failure.message : 'Arquivo inválido ou sem conexão')
  } finally {
    if (fileInput.value) fileInput.value.value = ''
  }
}

function changeGoal(direction: 1 | -1) {
  ui.weeklyGoal = Math.min(MAX_WEEKLY_GOAL, Math.max(1, ui.weeklyGoal + direction))
}

function restLabel(seconds: number) {
  return seconds < 120 ? `${seconds} s` : `${seconds / 60} min`
}
</script>

<template>
  <div class="pt-safe pb-nav mx-auto flex max-w-lg flex-col gap-6 px-4 lg:max-w-2xl lg:px-8 lg:pt-4">
    <h1 class="pt-4 font-display text-3xl font-extrabold tracking-wide uppercase">Ajustes</h1>

    <section aria-labelledby="settings-workout">
      <h2 id="settings-workout" class="mb-2 flex items-center gap-2 px-1 text-xs font-semibold tracking-wider text-subtle uppercase">
        <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path :d="ICONS.treino" />
        </svg>
        Treino
      </h2>
      <div class="divide-y divide-line rounded-2xl bg-surface">
        <div class="flex items-center gap-3 p-4">
          <div class="min-w-0 flex-1">
            <p class="font-medium">Meta semanal</p>
            <p class="text-xs text-subtle">Acompanhada no Início, junto das semanas seguidas na meta.</p>
          </div>
          <div class="flex items-center rounded-xl bg-raised">
            <button
              type="button"
              class="grid h-10 w-9 place-items-center text-xl text-muted active:text-accent-ink disabled:opacity-30"
              aria-label="Diminuir meta semanal"
              :disabled="ui.weeklyGoal <= 1"
              @click="changeGoal(-1)"
            >
              −
            </button>
            <p class="w-14 text-center leading-none" aria-live="polite">
              <span class="font-display text-2xl font-bold tabular-nums">{{ ui.weeklyGoal }}</span>
              <span class="block text-[10px] text-subtle">{{ ui.weeklyGoal === 1 ? 'treino' : 'treinos' }}</span>
            </p>
            <button
              type="button"
              class="grid h-10 w-9 place-items-center text-xl text-muted active:text-accent-ink disabled:opacity-30"
              aria-label="Aumentar meta semanal"
              :disabled="ui.weeklyGoal >= MAX_WEEKLY_GOAL"
              @click="changeGoal(1)"
            >
              +
            </button>
          </div>
        </div>

        <div class="p-4">
          <p class="font-medium">Descanso padrão</p>
          <p class="mb-3 text-xs text-subtle">Usado nos exercícios que não têm descanso próprio.</p>
          <div class="flex flex-wrap gap-2" role="radiogroup" aria-label="Descanso padrão">
            <button
              v-for="seconds in REST_PRESETS"
              :key="seconds"
              type="button"
              role="radio"
              class="rounded-full px-4 py-2 text-sm"
              :class="ui.defaultRest === seconds ? 'bg-accent font-semibold text-on-accent' : 'bg-raised text-fg'"
              :aria-checked="ui.defaultRest === seconds"
              @click="ui.defaultRest = seconds"
            >
              {{ restLabel(seconds) }}
            </button>
          </div>
        </div>

        <div class="p-4">
          <p class="font-medium">Passo do botão de carga</p>
          <p class="mb-3 text-xs text-subtle">Quanto o − e o + mudam a carga de uma série.</p>
          <div class="flex flex-wrap gap-2" role="radiogroup" aria-label="Passo do botão de carga">
            <button
              v-for="step in WEIGHT_STEPS"
              :key="step"
              type="button"
              role="radio"
              class="rounded-full px-4 py-2 text-sm"
              :class="ui.weightStep === step ? 'bg-accent font-semibold text-on-accent' : 'bg-raised text-fg'"
              :aria-checked="ui.weightStep === step"
              @click="ui.weightStep = step"
            >
              {{ String(step).replace('.', ',') }} kg
            </button>
          </div>
        </div>
      </div>
    </section>

    <section aria-labelledby="settings-appearance">
      <h2 id="settings-appearance" class="mb-2 flex items-center gap-2 px-1 text-xs font-semibold tracking-wider text-subtle uppercase">
        <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path :d="ICONS.aparencia" />
        </svg>
        Aparência
      </h2>
      <div class="rounded-2xl bg-surface p-4">
        <p class="mb-3 font-medium">Tema</p>
        <div class="grid grid-cols-3 rounded-xl bg-raised p-1" role="radiogroup" aria-label="Tema">
          <button
            v-for="option in THEME_OPTIONS"
            :key="option.key"
            type="button"
            role="radio"
            class="rounded-lg py-2 text-sm"
            :class="ui.theme === option.key ? 'bg-surface font-semibold text-fg shadow-sm' : 'text-muted'"
            :aria-checked="ui.theme === option.key"
            @click="ui.theme = option.key"
          >
            {{ option.label }}
          </button>
        </div>
      </div>
    </section>

    <section aria-labelledby="settings-data">
      <h2 id="settings-data" class="mb-2 flex items-center gap-2 px-1 text-xs font-semibold tracking-wider text-subtle uppercase">
        <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path :d="ICONS.dados" />
        </svg>
        Dados
      </h2>
      <div class="divide-y divide-line rounded-2xl bg-surface">
        <button type="button" class="flex w-full items-center gap-3 p-4 text-left" @click="exportBackup">
          <svg viewBox="0 0 24 24" class="h-5 w-5 shrink-0 text-accent-ink" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="ICONS.exportar" />
          </svg>
          <span class="min-w-0 flex-1">
            <span class="block font-medium">Exportar backup</span>
            <span class="block text-xs text-subtle">Baixa um arquivo .json com tudo</span>
          </span>
          <span class="text-subtle" aria-hidden="true">›</span>
        </button>
        <button type="button" class="flex w-full items-center gap-3 p-4 text-left" @click="fileInput?.click()">
          <svg viewBox="0 0 24 24" class="h-5 w-5 shrink-0 text-accent-ink" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="ICONS.restaurar" />
          </svg>
          <span class="min-w-0 flex-1">
            <span class="block font-medium">Restaurar backup</span>
            <span class="block text-xs text-subtle">Substitui suas fichas e treinos atuais</span>
          </span>
          <span class="text-subtle" aria-hidden="true">›</span>
        </button>
      </div>
      <input ref="fileInput" type="file" accept="application/json,.json" class="hidden" @change="importBackup" />
      <p class="mt-2 px-1 text-xs text-subtle">O backup inclui suas fichas, o histórico de cargas e os treinos do calendário.</p>
    </section>

    <p class="px-1 text-xs text-faint">Os ajustes ficam salvos neste aparelho.</p>
  </div>
</template>

<script setup lang="ts">
import { NAV_TABS } from '@/lib/nav'
import { plateBg } from '@/lib/plates'
import { useRoutineStore } from '@/stores/routine'
import { useSessionStore } from '@/stores/session'

/** Desktop replacement for the bottom tab bar, with the workouts listed for quick access. */
const routine = useRoutineStore()
const session = useSessionStore()
</script>

<template>
  <aside
    class="fixed inset-y-0 left-0 z-20 hidden w-60 flex-col gap-6 overflow-y-auto border-r border-line bg-surface px-3 py-6 lg:flex"
    aria-label="Navegação principal"
  >
    <RouterLink to="/" class="px-3 font-display text-3xl font-extrabold tracking-wide text-accent-ink uppercase">Pino</RouterLink>

    <RouterLink
      v-if="session.active"
      :to="`/treino/${session.active.workout_id}/sessao`"
      class="flex items-center gap-2 rounded-xl bg-accent/15 px-3 py-2 text-sm font-semibold text-accent-ink hover:bg-accent/25"
    >
      <span class="h-2 w-2 shrink-0 rounded-full bg-accent" aria-hidden="true" />
      <span class="truncate">Treino em andamento</span>
    </RouterLink>

    <nav>
      <ul class="flex flex-col gap-1">
        <li v-for="tab in NAV_TABS" :key="tab.to">
          <RouterLink
            :to="tab.to"
            class="flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-muted hover:bg-raised hover:text-fg"
            exact-active-class="!bg-raised !text-fg"
          >
            <svg viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path :d="tab.icon" />
            </svg>
            {{ tab.label }}
          </RouterLink>
        </li>
      </ul>
    </nav>

    <section v-if="routine.workouts.length" aria-labelledby="sidenav-workouts">
      <h2 id="sidenav-workouts" class="mb-2 px-3 text-xs font-semibold tracking-wider text-subtle uppercase">Suas fichas</h2>
      <ul class="flex flex-col gap-1">
        <li v-for="workout in routine.workouts" :key="workout.id">
          <RouterLink
            :to="`/treino/${workout.id}`"
            class="flex items-center gap-3 rounded-xl px-3 py-2 text-sm text-muted hover:bg-raised hover:text-fg"
            active-class="!bg-raised !text-fg"
          >
            <span class="h-3 w-3 shrink-0 rounded-full" :class="plateBg(workout.color)" aria-hidden="true" />
            <span class="truncate">{{ workout.name }}</span>
          </RouterLink>
        </li>
      </ul>
    </section>
  </aside>
</template>

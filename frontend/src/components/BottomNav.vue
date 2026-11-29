<script setup lang="ts">
import { NAV_TABS as TABS } from '@/lib/nav'
import { useSessionStore } from '@/stores/session'

const session = useSessionStore()
</script>

<template>
  <nav
    class="fixed inset-x-0 bottom-0 z-20 border-t border-line bg-bg/95 pb-[env(safe-area-inset-bottom)] backdrop-blur lg:hidden"
    aria-label="Navegação principal"
  >
    <ul class="mx-auto grid max-w-lg grid-cols-4">
      <li v-for="tab in TABS" :key="tab.to">
        <RouterLink
          :to="tab.to"
          class="relative flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium text-subtle"
          exact-active-class="!text-accent-ink"
        >
          <svg viewBox="0 0 24 24" class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="tab.icon" />
          </svg>
          {{ tab.label }}
          <span
            v-if="tab.to === '/' && session.active"
            class="absolute top-2 right-[calc(50%-18px)] h-2 w-2 rounded-full bg-accent"
            aria-label="Treino em andamento"
          />
        </RouterLink>
      </li>
    </ul>
  </nav>
</template>

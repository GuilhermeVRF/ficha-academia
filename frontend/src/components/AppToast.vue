<script setup lang="ts">
import { useUiStore } from '@/stores/ui'

/** Lift the toast above the bottom tab bar (phone) and clear the side menu (desktop) when they are shown. */
defineProps<{ aboveNav?: boolean; besideNav?: boolean }>()

const ui = useUiStore()
</script>

<template>
  <Transition
    enter-from-class="translate-y-4 opacity-0"
    leave-to-class="translate-y-4 opacity-0"
    enter-active-class="transition"
    leave-active-class="transition"
  >
    <div
      v-if="ui.toast"
      :key="ui.toast.id"
      :class="[
        aboveNav ? 'bottom-[calc(env(safe-area-inset-bottom)+5rem)] lg:bottom-6' : 'bottom-[calc(env(safe-area-inset-bottom)+1rem)]',
        { 'lg:left-64': besideNav },
      ]"
      class="fixed inset-x-4 z-50 mx-auto flex max-w-md items-center gap-3 rounded-xl bg-fg px-4 py-3 text-sm text-bg shadow-lg"
      role="status"
    >
      <span class="flex-1">{{ ui.toast.message }}</span>
      <button v-if="ui.toast.actionLabel" type="button" class="font-semibold text-accent-inverse" @click="ui.runToastAction">
        {{ ui.toast.actionLabel }}
      </button>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import SetRow from './SetRow.vue'
import { DEFAULT_CARDIO_SET, formatSet, sameSet } from '@/lib/format'
import { useRoutineStore } from '@/stores/routine'
import { useSessionStore } from '@/stores/session'
import { useUiStore } from '@/stores/ui'
import type { Exercise, SetData } from '@/types'

/** `tracking`: a workout is in progress, so sets can be checked off. */
const props = defineProps<{ exercise: Exercise; tracking?: boolean }>()

const routine = useRoutineStore()
const ui = useUiStore()
const session = useSessionStore()

const isDone = (index: number) => Boolean(props.tracking) && session.isDone(props.exercise.id, index)
const isCardio = computed(() => props.exercise.kind === 'cardio')

/** Index of the last edited set, offered as the source for "apply to all". */
const lastEdited = ref<number | null>(null)

const allDone = computed(() => props.exercise.sets.length > 0 && props.exercise.sets.every((_, i) => isDone(i)))
const applySource = computed(() => {
  if (lastEdited.value === null) return null
  const source = props.exercise.sets[lastEdited.value]
  if (!source) return null
  const differs = props.exercise.sets.some((item) => !sameSet(item, source))
  return differs ? source : null
})

function updateSet(index: number, value: SetData) {
  const sets = props.exercise.sets.map((item, i) => (i === index ? value : item))
  lastEdited.value = index
  routine.setSets(props.exercise.id, sets)
}

function addSet() {
  const last = props.exercise.sets.at(-1) ?? (isCardio.value ? DEFAULT_CARDIO_SET : { weight_kg: 0, reps: 10 })
  routine.setSets(props.exercise.id, [...props.exercise.sets, { ...last }])
}

function removeSet(index: number) {
  const previous = props.exercise.sets
  lastEdited.value = null
  routine.setSets(
    props.exercise.id,
    previous.filter((_, i) => i !== index),
  )
  ui.showToast(`Série ${index + 1} removida`, 'Desfazer', () => routine.setSets(props.exercise.id, previous))
}

function applyToAll() {
  const source = applySource.value
  if (!source) return
  routine.setSets(
    props.exercise.id,
    props.exercise.sets.map(() => ({ ...source })),
  )
  lastEdited.value = null
}
</script>

<template>
  <article class="rounded-2xl bg-surface p-3" :class="{ 'ring-1 ring-accent/40': allDone }">
    <header class="mb-2 flex items-center gap-2">
      <span class="drag-handle -ml-1 cursor-grab touch-none px-1 text-faint select-none" aria-label="Arrastar">⋮⋮</span>
      <RouterLink :to="`/exercicio/${exercise.id}`" class="flex min-w-0 flex-1 items-center gap-2">
        <img
          v-if="exercise.images[0]"
          :src="exercise.images[0]"
          alt=""
          loading="lazy"
          class="h-9 w-9 shrink-0 rounded-md bg-white object-cover"
        />
        <span class="truncate font-semibold text-fg">{{ exercise.name }}</span>
      </RouterLink>
      <span v-if="exercise.rest_seconds" class="text-xs text-subtle">⏱ {{ exercise.rest_seconds }}s</span>
      <RouterLink :to="`/exercicio/${exercise.id}`" class="px-1 text-subtle" aria-label="Detalhes">›</RouterLink>
    </header>
    <p v-if="exercise.notes" class="mb-2 text-xs text-subtle">{{ exercise.notes }}</p>

    <div class="flex flex-col gap-1.5">
      <SetRow
        v-for="(item, index) in exercise.sets"
        :key="index"
        :set="item"
        :index="index"
        :done="isDone(index)"
        :checkable="Boolean(tracking)"
        :weight-step="ui.weightStep"
        :kind="exercise.kind"
        @update="updateSet(index, $event)"
        @remove="removeSet(index)"
        @toggle="session.toggle(exercise.id, index, isCardio ? 0 : exercise.rest_seconds)"
      />
    </div>

    <div class="mt-2 flex flex-wrap gap-2">
      <button type="button" class="rounded-lg px-3 py-1.5 text-sm text-muted active:bg-raised" @click="addSet">
        {{ isCardio ? '+ bloco' : '+ série' }}
      </button>
      <button
        v-if="applySource"
        type="button"
        class="rounded-lg bg-accent/10 px-3 py-1.5 text-sm text-accent-ink active:bg-accent/20"
        @click="applyToAll"
      >
        Aplicar {{ formatSet(applySource, exercise.kind) }} a todas
      </button>
    </div>
  </article>
</template>

<script setup lang="ts">
import { watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppToast from './components/AppToast.vue'
import BottomNav from './components/BottomNav.vue'
import SideNav from './components/SideNav.vue'
import { useAuthStore } from './stores/auth'
import { useHistoryStore } from './stores/history'
import { useRoutineStore } from './stores/routine'
import { useSessionStore } from './stores/session'

const auth = useAuthStore()
const history = useHistoryStore()
const routine = useRoutineStore()
const session = useSessionStore()
const route = useRoute()
const router = useRouter()

watch(
  () => auth.user?.id,
  (id) => {
    if (id) {
      routine.unauthorized = false
      void session.init()
      void routine.init().then(() => history.init())
    } else {
      routine.reset()
      history.reset()
      session.reset()
    }
  },
  { immediate: true },
)

// Any API call answering 401 means the session ended: ask to sign in again and come back here.
watch(
  () => routine.unauthorized,
  (expired) => {
    if (!expired || !auth.user) return
    auth.expire()
    const back = router.currentRoute.value.fullPath
    void router.replace({ path: '/entrar', query: back === '/' ? {} : { voltar: back } })
  },
)
</script>

<template>
  <!-- On desktop (lg) the side menu replaces the bottom tab bar on every signed-in screen. -->
  <SideNav v-if="auth.user && !route.meta.public" />
  <div :class="{ 'lg:pl-60': auth.user && !route.meta.public }">
    <RouterView v-if="!auth.user || routine.loaded" />
    <div v-else class="grid min-h-dvh place-items-center text-subtle">Carregando…</div>
  </div>
  <BottomNav v-if="auth.user && route.meta.tab" />
  <AppToast :above-nav="Boolean(auth.user && route.meta.tab)" :beside-nav="Boolean(auth.user && !route.meta.public)" />
</template>

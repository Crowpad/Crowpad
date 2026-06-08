<template>
  <div class="app">
    <header>
      <h1>🐦 Crowpad</h1>
      <p class="tagline">Solana Launchpad Protocol</p>
    </header>
    <main>
      <LaunchList v-if="!selectedId" @select="selectedId = $event" />
      <LaunchDetail v-else :project-id="selectedId" @back="selectedId = null" />
    </main>
  </div>
</template>

<script setup>
import { ref } from "vue";
import LaunchList from "./components/LaunchList.vue";
import LaunchDetail from "./components/LaunchDetail.vue";

const selectedId = ref(null);
</script>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Segoe UI', sans-serif; background: #0d0d14; color: #e2e8f0; }
.app { max-width: 900px; margin: 0 auto; padding: 24px 16px; }
header { text-align: center; margin-bottom: 32px; }
header h1 { font-size: 2rem; color: #a78bfa; }
header .tagline { color: #64748b; font-size: 0.9rem; margin-top: 4px; }
button { cursor: pointer; border: none; border-radius: 8px; padding: 8px 16px; font-size: 0.9rem; }
input { background: #1e1e2e; border: 1px solid #334155; color: #e2e8f0; border-radius: 8px; padding: 8px 12px; font-size: 0.9rem; }
</style>

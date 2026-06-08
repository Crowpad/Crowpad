<template>
  <div>
    <div class="toolbar">
      <h2>Active Launches</h2>
      <button class="btn-primary" @click="showCreate = !showCreate">+ New Project</button>
    </div>

    <div v-if="showCreate" class="card form-card">
      <h3>Create Launch</h3>
      <input v-model="form.name" placeholder="Project name" />
      <input v-model="form.symbol" placeholder="Symbol (e.g. CRW)" />
      <input v-model="form.description" placeholder="Description" />
      <input v-model.number="form.raise_target" placeholder="Raise target (SOL)" type="number" />
      <input v-model.number="form.base_price" placeholder="Base token price (SOL)" type="number" step="0.0001" />
      <button class="btn-primary" @click="createProject">Launch</button>
    </div>

    <div v-if="loading" class="muted">Loading...</div>
    <div v-else-if="!projects.length" class="muted">No launches yet. Create one above.</div>
    <div v-else class="project-grid">
      <div v-for="p in projects" :key="p.id" class="card project-card" @click="$emit('select', p.id)">
        <div class="proj-header">
          <span class="symbol">{{ p.symbol }}</span>
          <span :class="['badge', `badge-${p.status}`]">{{ p.status }}</span>
        </div>
        <div class="proj-name">{{ p.name }}</div>
        <div class="proj-stats">
          <span>{{ p.sol_raised.toFixed(2) }} / {{ p.raise_target }} SOL</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPct(p) + '%' }"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import axios from "axios";

const emit = defineEmits(["select"]);
const projects = ref([]);
const loading = ref(true);
const showCreate = ref(false);
const form = ref({ name: "", symbol: "", description: "", raise_target: 100, base_price: 0.001 });

async function load() {
  loading.value = true;
  const r = await axios.get("/api/projects");
  projects.value = r.data;
  loading.value = false;
}

async function createProject() {
  await axios.post("/api/projects", form.value);
  showCreate.value = false;
  form.value = { name: "", symbol: "", description: "", raise_target: 100, base_price: 0.001 };
  await load();
}

function progressPct(p) {
  return Math.min((p.sol_raised / p.raise_target) * 100, 100);
}

onMounted(load);
</script>

<style scoped>
.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.btn-primary { background: #7c3aed; color: white; padding: 8px 18px; }
.btn-primary:hover { background: #6d28d9; }
.form-card { display: flex; flex-direction: column; gap: 10px; margin-bottom: 20px; }
.project-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
.card { background: #1e1e2e; border: 1px solid #2d2d3f; border-radius: 12px; padding: 16px; }
.project-card { cursor: pointer; transition: border-color 0.2s; }
.project-card:hover { border-color: #7c3aed; }
.proj-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.symbol { font-weight: 700; font-size: 1.1rem; color: #a78bfa; }
.proj-name { font-size: 0.95rem; color: #cbd5e1; margin-bottom: 8px; }
.proj-stats { font-size: 0.8rem; color: #64748b; margin-bottom: 6px; }
.badge { font-size: 0.7rem; padding: 2px 8px; border-radius: 20px; }
.badge-pending { background: #334155; color: #94a3b8; }
.badge-active { background: #1e3a5f; color: #60a5fa; }
.badge-funded { background: #14532d; color: #4ade80; }
.badge-failed { background: #450a0a; color: #f87171; }
.badge-distributed { background: #312e81; color: #a78bfa; }
.progress-bar { height: 4px; background: #2d2d3f; border-radius: 4px; overflow: hidden; }
.progress-fill { height: 100%; background: #7c3aed; transition: width 0.3s; }
.muted { color: #475569; font-size: 0.9rem; }
</style>

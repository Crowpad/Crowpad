<template>
  <div>
    <button class="btn-back" @click="$emit('back')">← Back</button>

    <div v-if="!project" class="muted">Loading...</div>
    <div v-else>
      <div class="card proj-hero">
        <div class="hero-row">
          <div>
            <span class="symbol">{{ project.symbol }}</span>
            <span :class="['badge', `badge-${project.status}`]">{{ project.status }}</span>
          </div>
          <div class="actions">
            <button v-if="project.status === 'pending'" class="btn-primary" @click="activate">Activate</button>
            <button v-if="project.status === 'active'" class="btn-warn" @click="finalize">Finalize</button>
            <button v-if="project.status === 'funded'" class="btn-primary" @click="distribute">Distribute</button>
          </div>
        </div>
        <h2>{{ project.name }}</h2>
        <p class="desc">{{ project.description }}</p>
        <div class="stats-row">
          <div class="stat"><div class="stat-val">{{ project.sol_raised.toFixed(4) }}</div><div class="stat-lbl">SOL Raised</div></div>
          <div class="stat"><div class="stat-val">{{ project.raise_target }}</div><div class="stat-lbl">Target SOL</div></div>
          <div class="stat"><div class="stat-val">{{ project.tokens_sold.toFixed(2) }}</div><div class="stat-lbl">Tokens Sold</div></div>
          <div class="stat"><div class="stat-val">{{ spotPrice.toFixed(6) }}</div><div class="stat-lbl">Spot Price (SOL)</div></div>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPct + '%' }"></div>
        </div>
      </div>

      <div v-if="project.status === 'active'" class="card">
        <h3>Contribute</h3>
        <div class="row-form">
          <input v-model="contrib.contributor" placeholder="Wallet address" />
          <input v-model.number="contrib.sol_amount" placeholder="SOL amount" type="number" step="0.1" />
          <button class="btn-primary" @click="contribute">Contribute</button>
        </div>
        <p v-if="contribMsg" class="msg">{{ contribMsg }}</p>
      </div>

      <div class="card">
        <h3>AI Project Analysis</h3>
        <button v-if="!analysis" class="btn-primary" @click="analyze" :disabled="analyzing">
          {{ analyzing ? 'Analyzing...' : 'Run Analysis' }}
        </button>
        <div v-if="analysis" class="analysis">
          <div class="score-grid">
            <div class="score-item"><span>Team</span><strong>{{ analysis.team_score }}/25</strong></div>
            <div class="score-item"><span>Product</span><strong>{{ analysis.product_score }}/25</strong></div>
            <div class="score-item"><span>Tokenomics</span><strong>{{ analysis.tokenomics_score }}/25</strong></div>
            <div class="score-item"><span>Risk</span><strong>{{ analysis.risk_score }}/25</strong></div>
          </div>
          <div class="total">Total: {{ analysis.total_score }}/100 — <span :class="`rec-${analysis.recommendation}`">{{ analysis.recommendation.toUpperCase() }}</span></div>
          <p class="summary">{{ analysis.summary }}</p>
        </div>
      </div>

      <div class="card">
        <h3>Contributors ({{ contributions.length }})</h3>
        <div v-if="!contributions.length" class="muted">No contributions yet.</div>
        <table v-else>
          <tr><th>Wallet</th><th>SOL</th><th>Tokens</th><th>Refunded</th></tr>
          <tr v-for="c in contributions" :key="c.id">
            <td>{{ c.contributor.slice(0, 10) }}…</td>
            <td>{{ c.sol_amount.toFixed(4) }}</td>
            <td>{{ c.tokens_allocated.toFixed(2) }}</td>
            <td>{{ c.refunded ? 'Yes' : 'No' }}</td>
          </tr>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import axios from "axios";

const props = defineProps(["projectId"]);
const emit = defineEmits(["back"]);

const project = ref(null);
const spotPrice = ref(0);
const contributions = ref([]);
const contrib = ref({ contributor: "", sol_amount: 1 });
const contribMsg = ref("");
const analysis = ref(null);
const analyzing = ref(false);

const progressPct = computed(() =>
  project.value ? Math.min((project.value.sol_raised / project.value.raise_target) * 100, 100) : 0
);

async function load() {
  const [pr, sp, cs] = await Promise.all([
    axios.get(`/api/projects/${props.projectId}`),
    axios.get(`/api/projects/${props.projectId}/price`),
    axios.get(`/api/projects/${props.projectId}/contributions`),
  ]);
  project.value = pr.data;
  spotPrice.value = sp.data.spot_price_sol;
  contributions.value = cs.data;
}

async function activate() { await axios.post(`/api/projects/${props.projectId}/activate`); await load(); }
async function finalize() { await axios.post(`/api/projects/${props.projectId}/finalize`); await load(); }
async function distribute() { await axios.post(`/api/projects/${props.projectId}/distribute`); await load(); }

async function contribute() {
  try {
    await axios.post(`/api/projects/${props.projectId}/contribute`, contrib.value);
    contribMsg.value = "Contribution successful!";
    await load();
  } catch (e) {
    contribMsg.value = e.response?.data?.error || "Error";
  }
}

async function analyze() {
  analyzing.value = true;
  const r = await axios.post("/api/agent/analyze", { description: project.value.description });
  analysis.value = r.data;
  analyzing.value = false;
}

onMounted(load);
</script>

<style scoped>
.btn-back { background: #1e1e2e; color: #94a3b8; border: 1px solid #334155; margin-bottom: 16px; }
.btn-primary { background: #7c3aed; color: white; }
.btn-warn { background: #b45309; color: white; }
.card { background: #1e1e2e; border: 1px solid #2d2d3f; border-radius: 12px; padding: 20px; margin-bottom: 16px; }
.proj-hero h2 { font-size: 1.5rem; margin: 8px 0; }
.hero-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.symbol { font-size: 1.2rem; font-weight: 700; color: #a78bfa; margin-right: 8px; }
.desc { color: #64748b; font-size: 0.9rem; margin-bottom: 12px; }
.stats-row { display: flex; gap: 20px; margin: 12px 0; flex-wrap: wrap; }
.stat { text-align: center; }
.stat-val { font-size: 1.1rem; font-weight: 600; color: #a78bfa; }
.stat-lbl { font-size: 0.7rem; color: #475569; }
.progress-bar { height: 6px; background: #2d2d3f; border-radius: 6px; overflow: hidden; margin-top: 12px; }
.progress-fill { height: 100%; background: #7c3aed; }
.badge { font-size: 0.7rem; padding: 2px 8px; border-radius: 20px; }
.badge-pending { background: #334155; color: #94a3b8; }
.badge-active { background: #1e3a5f; color: #60a5fa; }
.badge-funded { background: #14532d; color: #4ade80; }
.badge-failed { background: #450a0a; color: #f87171; }
.badge-distributed { background: #312e81; color: #a78bfa; }
.row-form { display: flex; gap: 8px; flex-wrap: wrap; }
.row-form input { flex: 1; min-width: 160px; }
.msg { margin-top: 8px; color: #4ade80; font-size: 0.85rem; }
.score-grid { display: flex; gap: 16px; margin-bottom: 8px; flex-wrap: wrap; }
.score-item { background: #12121f; border-radius: 8px; padding: 8px 16px; display: flex; flex-direction: column; align-items: center; }
.score-item span { font-size: 0.7rem; color: #475569; }
.score-item strong { font-size: 1.1rem; color: #a78bfa; }
.total { font-size: 0.9rem; color: #cbd5e1; margin-bottom: 6px; }
.summary { font-size: 0.85rem; color: #64748b; }
.rec-invest { color: #4ade80; }
.rec-watch { color: #fbbf24; }
.rec-pass { color: #f87171; }
table { width: 100%; border-collapse: collapse; font-size: 0.85rem; margin-top: 8px; }
th { color: #475569; text-align: left; padding: 4px 8px; border-bottom: 1px solid #2d2d3f; }
td { padding: 4px 8px; color: #cbd5e1; }
.actions { display: flex; gap: 8px; }
.muted { color: #475569; font-size: 0.9rem; }
</style>

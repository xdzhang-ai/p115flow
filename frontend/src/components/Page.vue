<template>
  <div class="p115-page">
    <v-card variant="tonal" color="primary" class="mb-3">
      <v-card-item>
        <template #prepend>
          <v-avatar size="40" rounded><v-icon size="24">mdi-cloud-sync-outline</v-icon></v-avatar>
        </template>
        <v-card-title class="text-body-1">115 订阅直连</v-card-title>
        <v-card-subtitle class="text-caption">订阅 → 搜索 → 转存 → STRM → 媒体库</v-card-subtitle>
        <template #append>
          <v-btn size="small" variant="tonal" prepend-icon="mdi-refresh" :loading="loading" @click="load">刷新</v-btn>
          <v-btn class="ml-2" size="small" color="primary" variant="flat" prepend-icon="mdi-sync"
                 :loading="syncing" @click="runSync">立即同步</v-btn>
        </template>
      </v-card-item>
    </v-card>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-3" closable @click:close="error = null">{{ error }}</v-alert>

    <!-- 订阅任务流 -->
    <div class="d-flex align-center mb-2">
      <span class="text-subtitle-1 font-weight-medium">任务流</span>
      <v-chip size="x-small" variant="tonal" class="ml-2">{{ pipelines.length }} 个订阅</v-chip>
    </div>

    <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-2" />

    <v-card v-for="item in pipelines" :key="item.subscribe_id" variant="outlined" class="mb-3 p115-flow">
      <v-card-item class="py-2">
        <v-card-title class="text-body-2 d-flex align-center flex-wrap ga-2">
          {{ item.title }}
          <span v-if="item.season" class="text-caption text-medium-emphasis">第 {{ item.season }} 季</span>
          <v-chip :color="chipColor(item.status)" size="x-small" variant="flat">{{ stateLabel(item.status) }}</v-chip>
          <v-chip v-if="episodeText(item)" size="x-small" variant="tonal">{{ episodeText(item) }}</v-chip>
        </v-card-title>
        <v-card-subtitle class="text-caption">
          {{ formatTime(item.time) }}<span v-if="item.message"> · {{ item.message }}</span>
        </v-card-subtitle>
      </v-card-item>
      <v-card-text class="pt-0 pb-2">
        <div class="p115-steps">
          <div v-for="(step, i) in item.steps" :key="step.key" class="p115-step" :class="`is-${step.state}`">
            <div v-if="i > 0" class="p115-line" :class="i <= item.node ? 'is-done' : ''" />
            <div class="p115-node">
              <div class="p115-dot">
                <v-icon v-if="step.state === 'done'" size="12">mdi-check</v-icon>
                <v-icon v-else-if="step.state === 'current'" size="12">mdi-circle</v-icon>
              </div>
              <div class="p115-label">{{ step.label }}</div>
            </div>
          </div>
        </div>
      </v-card-text>
    </v-card>

    <v-card v-if="!pipelines.length && !loading" variant="outlined">
      <v-card-text class="text-caption text-medium-emphasis">当前没有运行中的订阅</v-card-text>
    </v-card>

    <!-- 最近活动 -->
    <v-card variant="outlined" class="mt-4">
      <v-card-item>
        <v-card-title class="text-subtitle-1">最近活动</v-card-title>
        <template #append>
          <span class="text-caption text-medium-emphasis">共 {{ history.length }} 条</span>
        </template>
      </v-card-item>
      <v-divider />
      <v-list v-if="history.length" density="compact" lines="two">
        <v-list-item v-for="item in history" :key="item.id">
          <template #prepend>
            <v-chip :color="chipColor(item.status)" size="small" variant="flat" class="mr-3 p115-chip">
              {{ stateLabel(item.status) }}
            </v-chip>
          </template>
          <v-list-item-title class="text-body-2">
            {{ item.title || '未命名' }}
            <span v-if="item.season" class="text-caption text-medium-emphasis ml-1">第 {{ item.season }} 季</span>
          </v-list-item-title>
          <v-list-item-subtitle class="text-caption">
            {{ formatTime(item.ts) }}<span v-if="item.message"> · {{ item.message }}</span>
          </v-list-item-subtitle>
        </v-list-item>
      </v-list>
      <v-card-text v-else class="text-caption text-medium-emphasis">还没有记录</v-card-text>
    </v-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

const props = defineProps({
  model: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['action'])

const loading = ref(false)
const syncing = ref(false)
const error = ref(null)
const pipelines = ref([])
const history = ref([])

const STATE_MAP = {
  ok: { label: '成功', color: 'success' },
  success: { label: '成功', color: 'success' },
  transferred: { label: '已转存', color: 'success' },
  offline_submitted: { label: '已提交离线', color: 'success' },
  skip: { label: '已完成', color: 'success' },
  info: { label: '信息', color: 'info' },
  no_match: { label: '未找到资源', color: 'info' },
  no_candidate: { label: '无候选', color: 'info' },
  no_transfer: { label: '无需转存', color: 'info' },
  pending: { label: '等待触发', color: 'default' },
  dry_run: { label: '试运行', color: 'secondary' },
  need_vip: { label: '需要会员', color: 'deep-orange' },
  offline_disabled: { label: '未开离线', color: 'secondary' },
  rate_limited: { label: '被限流', color: 'deep-orange' },
  offline_failed: { label: '离线失败', color: 'error' },
  failed: { label: '失败', color: 'error' },
  fail: { label: '失败', color: 'error' },
  error: { label: '失败', color: 'error' },
}

function stateOf(status) {
  return STATE_MAP[String(status || '').toLowerCase()] || { label: status || '未知', color: 'default' }
}
function stateLabel(status) { return stateOf(status).label }
function chipColor(status) { return stateOf(status).color }

function episodeText(item) {
  if (item.total_episode == null) return ''
  const lack = Number(item.lack_episode || 0)
  const total = Number(item.total_episode || 0)
  return `${total - lack}/${total} 集`
}

function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(Number(ts) * 1000)
  if (Number.isNaN(d.getTime())) return ''
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

async function load() {
  loading.value = true
  error.value = null
  try {
    const [flow, hist] = await Promise.all([
      props.api.get('plugin/P115Flow/pipeline').catch(() => null),
      props.api.get('plugin/P115Flow/history').catch(() => null),
    ])
    if (flow) pipelines.value = (flow.data || flow || []).slice(0, 20)
    if (hist) {
      const data = hist.data || hist
      history.value = (Array.isArray(data) ? data : (data.items || [])).slice(0, 15)
    }
  } catch (e) {
    error.value = String(e?.message || e)
  } finally {
    loading.value = false
  }
}

async function runSync() {
  syncing.value = true
  error.value = null
  try {
    await props.api.post('plugin/P115Flow/sync', {})
    emit('action', 'sync')
    await load()
  } catch (e) {
    error.value = String(e?.message || e)
  } finally {
    syncing.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.p115-page { width: 100%; }
.p115-chip { min-width: 64px; justify-content: center; }

.p115-flow { overflow: hidden; }
.p115-steps { display: flex; align-items: flex-start; width: 100%; padding-top: 4px; }
.p115-step { display: flex; align-items: center; flex: 1; min-width: 0; }
.p115-step:last-child { flex: 0 0 auto; }
.p115-line { flex: 1; height: 2px; background: rgba(255, 255, 255, 0.12); margin: 0 2px; align-self: center; margin-top: -18px; }
.p115-line.is-done { background: rgb(var(--v-theme-success)); }
.p115-node { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.p115-dot {
  width: 18px; height: 18px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  background: rgba(255, 255, 255, 0.12); color: rgba(255, 255, 255, 0.6);
}
.is-done .p115-dot { background: rgb(var(--v-theme-success)); color: #fff; }
.is-current .p115-dot { background: rgb(var(--v-theme-primary)); color: #fff; box-shadow: 0 0 0 3px rgba(var(--v-theme-primary), 0.25); }
.p115-label { font-size: 11px; line-height: 1.2; white-space: nowrap; color: rgba(255, 255, 255, 0.55); }
.is-done .p115-label { color: rgba(255, 255, 255, 0.8); }
.is-current .p115-label { color: rgb(var(--v-theme-primary)); font-weight: 600; }
</style>

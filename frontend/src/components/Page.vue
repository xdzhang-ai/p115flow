<template>
  <div class="p115-page">
    <!-- 顶部 -->
    <v-card variant="tonal" color="primary" class="mb-3">
      <v-card-item>
        <template #prepend>
          <v-avatar size="40" rounded>
            <v-icon size="24">mdi-cloud-sync-outline</v-icon>
          </v-avatar>
        </template>
        <v-card-title class="text-body-1">115 订阅直连</v-card-title>
        <v-card-subtitle class="text-caption">
          订阅缺集 → 找源 → 转存 → STRM → 刷新媒体库
        </v-card-subtitle>
        <template #append>
          <v-btn size="small" variant="tonal" prepend-icon="mdi-refresh" :loading="loading" @click="load">刷新</v-btn>
          <v-btn class="ml-2" size="small" color="primary" variant="flat" prepend-icon="mdi-sync"
                 :loading="syncing" @click="runSync">立即同步</v-btn>
        </template>
      </v-card-item>
    </v-card>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-3" closable @click:close="error = null">{{ error }}</v-alert>

    <!-- 统计 -->
    <v-row dense class="mb-1">
      <v-col v-for="item in stats" :key="item.label" cols="6" md="3">
        <v-card variant="outlined">
          <v-card-text class="text-center py-3">
            <div class="text-h6" :class="item.color ? `text-${item.color}` : ''">{{ item.value }}</div>
            <div class="text-caption text-medium-emphasis">{{ item.label }}</div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- 运行信息 -->
    <v-card variant="outlined" class="mb-3">
      <v-card-text class="py-2 d-flex flex-wrap ga-2 align-center">
        <v-chip size="small" :color="status.enabled ? 'success' : 'default'" variant="flat">
          {{ status.enabled ? '已启用' : '已停用' }}
        </v-chip>
        <v-chip size="small" variant="tonal" prepend-icon="mdi-clock-outline">兜底 {{ status.cron || '-' }}</v-chip>
        <v-chip size="small" variant="tonal" prepend-icon="mdi-folder-cloud-outline">转存 {{ status.transfer_root || '-' }}</v-chip>
        <v-chip size="small" variant="tonal" prepend-icon="mdi-television-classic">媒体库 {{ status.mediaserver_name || '未设置' }}</v-chip>
      </v-card-text>
    </v-card>

    <!-- 最近同步 -->
    <v-card variant="outlined">
      <v-card-item>
        <v-card-title class="text-subtitle-1">最近同步</v-card-title>
        <template #append>
          <span class="text-caption text-medium-emphasis">共 {{ history.length }} 条</span>
        </template>
      </v-card-item>
      <v-divider />
      <v-progress-linear v-if="loading" indeterminate color="primary" />
      <v-list v-if="history.length" density="compact" lines="two">
        <v-list-item v-for="item in history" :key="item.id">
          <template #prepend>
            <v-chip :color="stateOf(item).color" size="small" variant="flat" class="mr-3 p115-chip">
              {{ stateOf(item).label }}
            </v-chip>
          </template>
          <v-list-item-title class="text-body-2">
            {{ item.title || '未命名' }}
            <span v-if="item.season" class="text-caption text-medium-emphasis ml-1">第 {{ item.season }} 季</span>
            <span v-if="item.episodes" class="text-caption text-medium-emphasis ml-1">第 {{ item.episodes }} 集</span>
          </v-list-item-title>
          <v-list-item-subtitle class="text-caption">
            {{ formatTime(item.ts) }}<span v-if="item.message"> · {{ item.message }}</span>
          </v-list-item-subtitle>
        </v-list-item>
      </v-list>
      <v-card-text v-else-if="!loading" class="text-caption text-medium-emphasis">还没有同步记录</v-card-text>
    </v-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

const props = defineProps({
  model: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['action'])

const loading = ref(false)
const syncing = ref(false)
const error = ref(null)
const status = ref({})
const history = ref([])

const STATE_MAP = {
  ok: { label: '成功', color: 'success' },
  success: { label: '成功', color: 'success' },
  transferred: { label: '已转存', color: 'success' },
  offline_submitted: { label: '已提交离线', color: 'success' },
  skip: { label: '跳过', color: 'warning' },
  no_match: { label: '未找到资源', color: 'info' },
  no_candidate: { label: '无候选', color: 'info' },
  no_transfer: { label: '无需转存', color: 'info' },
  info: { label: '信息', color: 'info' },
  dry_run: { label: '试运行', color: 'secondary' },
  need_vip: { label: '需要会员', color: 'deep-orange' },
  offline_disabled: { label: '未开离线', color: 'secondary' },
  rate_limited: { label: '被限流', color: 'deep-orange' },
  offline_failed: { label: '离线失败', color: 'error' },
  failed: { label: '失败', color: 'error' },
  fail: { label: '失败', color: 'error' },
  error: { label: '失败', color: 'error' },
}

function stateOf(item) {
  return STATE_MAP[String(item?.status || '').toLowerCase()] || { label: item?.status || '未知', color: 'default' }
}

function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(Number(ts) * 1000)
  if (Number.isNaN(d.getTime())) return ''
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

const store = computed(() => status.value.store || {})
const stats = computed(() => [
  { label: '同步记录', value: store.value.total ?? '-' },
  { label: '今日', value: store.value.today ?? '-' },
  { label: '成功', value: store.value.success ?? '-', color: 'success' },
  { label: '失败', value: store.value.failed ?? '-', color: store.value.failed ? 'error' : '' },
])

async function load() {
  loading.value = true
  error.value = null
  try {
    const [st, hist] = await Promise.all([
      props.api.get('plugin/P115Flow/status').catch(() => null),
      props.api.get('plugin/P115Flow/history').catch(() => null),
    ])
    if (st) status.value = st.data || st || {}
    if (hist) {
      const data = hist.data || hist
      history.value = (Array.isArray(data) ? data : (data.items || [])).slice(0, 30)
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
</style>

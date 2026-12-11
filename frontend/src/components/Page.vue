<template>
  <div class="p115-page">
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
          <v-btn size="small" variant="tonal" prepend-icon="mdi-refresh" :loading="loading" @click="load">
            刷新
          </v-btn>
          <v-btn class="ml-2" size="small" color="primary" variant="flat" prepend-icon="mdi-sync"
                 :loading="syncing" @click="runSync">
            立即同步
          </v-btn>
        </template>
      </v-card-item>
    </v-card>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-3" closable @click:close="error = null">
      {{ error }}
    </v-alert>

    <v-row dense class="mb-2">
      <v-col v-for="item in stats" :key="item.label" cols="6" md="3">
        <v-card variant="outlined">
          <v-card-text class="text-center py-3">
            <div class="text-h6">{{ item.value }}</div>
            <div class="text-caption text-medium-emphasis">{{ item.label }}</div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-card variant="outlined">
      <v-card-item>
        <v-card-title class="text-subtitle-1">最近同步</v-card-title>
      </v-card-item>
      <v-card-text>
        <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-2" />
        <div v-if="!history.length && !loading" class="text-caption text-medium-emphasis">
          还没有记录
        </div>
        <v-timeline v-else density="compact" side="end">
          <v-timeline-item v-for="(item, i) in history" :key="i" :dot-color="dotColor(item)" size="small">
            <div class="d-flex align-center flex-wrap">
              <v-chip size="x-small" :color="dotColor(item)" variant="flat" class="mr-2">{{ item.status }}</v-chip>
              <span class="text-body-2">{{ item.title || item.media_type || '-' }}</span>
              <span v-if="item.detail" class="text-caption text-medium-emphasis ml-2">{{ item.detail }}</span>
            </div>
            <div class="text-caption text-medium-emphasis">{{ item.created_at || item.time || '' }}</div>
          </v-timeline-item>
        </v-timeline>
      </v-card-text>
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

const stats = computed(() => [
  { label: '状态', value: status.value.enabled === false ? '已停用' : '运行中' },
  { label: '已转存文件', value: status.value.total_files ?? '-' },
  { label: '解析到 STRM', value: status.value.total_strm ?? '-' },
  { label: '同步记录', value: history.value.length },
])

function dotColor(item) {
  const s = String(item.status || '')
  if (s.includes('ok') || s.includes('success')) return 'success'
  if (s.includes('fail') || s.includes('error')) return 'error'
  if (s.includes('skip')) return 'warning'
  return 'info'
}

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
      history.value = Array.isArray(data) ? data : (data.items || [])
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
.p115-page {
  width: 100%;
}
</style>

<template>
  <div class="p115-config">
    <!-- 顶部标题 -->
    <v-card class="mb-4" variant="tonal" color="primary">
      <v-card-item>
        <template #prepend>
          <v-avatar size="42" rounded>
            <v-icon size="26" color="primary">mdi-cloud-sync-outline</v-icon>
          </v-avatar>
        </template>
        <v-card-title class="text-body-1 font-weight-bold">115 订阅直连</v-card-title>
        <v-card-subtitle class="text-caption">
          订阅缺集 → 找源 → 转存/离线 → STRM → 刷新媒体库
        </v-card-subtitle>
        <template #append>
          <v-chip :color="config.enabled ? 'success' : 'default'" size="small" variant="flat">
            {{ config.enabled ? '已启用' : '未启用' }}
          </v-chip>
        </template>
      </v-card-item>
    </v-card>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-3" closable @click:close="error = null">
      {{ error }}
    </v-alert>

    <!-- 分组导航 -->
    <v-tabs v-model="tab" color="primary" density="comfortable" show-arrows class="mb-3">
      <v-tab v-for="item in tabs" :key="item.key" :value="item.key">
        <v-icon start size="18">{{ item.icon }}</v-icon>{{ item.title }}
      </v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <!-- 基础 -->
      <v-window-item value="basic">
        <v-card variant="outlined" class="mb-3">
          <v-card-item>
            <v-card-title class="text-subtitle-1">运行设置</v-card-title>
          </v-card-item>
          <v-card-text>
            <v-row dense>
              <v-col cols="12" md="4">
                <v-switch v-model="config.enabled" label="启用插件" color="primary" inset hide-details />
              </v-col>
              <v-col cols="12" md="4">
                <v-switch v-model="config.dry_run" label="试运行" color="warning" inset hide-details
                          hint="只计算不转存" persistent-hint />
              </v-col>
              <v-col cols="12" md="4">
                <v-switch v-model="config.notify" label="同步后通知" color="primary" inset hide-details />
              </v-col>
            </v-row>
            <v-row dense class="mt-2">
              <v-col cols="12" md="6">
                <v-text-field v-model="config.cron" label="兜底同步周期（Cron）" variant="outlined" density="comfortable"
                              hint="事件触发为主，这里仅兜底，例：0 */2 * * *" persistent-hint />
              </v-col>
            </v-row>
          </v-card-text>
        </v-card>
      </v-window-item>

      <!-- 搜索 -->
      <v-window-item value="search">
        <v-card variant="outlined" class="mb-3">
          <v-card-item>
            <v-card-title class="text-subtitle-1">网盘搜索（pansou）</v-card-title>
          </v-card-item>
          <v-card-text>
            <v-row dense>
              <v-col cols="12" md="8">
                <v-text-field v-model="config.pansou_url" label="搜索地址 *" variant="outlined" density="comfortable"
                              placeholder="http://your-host:port" hint="pansou 兼容服务地址" persistent-hint />
              </v-col>
              <v-col cols="6" md="2">
                <v-text-field v-model.number="config.pansou_result_limit" label="结果上限" type="number"
                              variant="outlined" density="comfortable" />
              </v-col>
              <v-col cols="6" md="2">
                <v-text-field v-model.number="config.pansou_timeout" label="超时（秒）" type="number"
                              variant="outlined" density="comfortable" />
              </v-col>
            </v-row>
            <v-row dense class="mt-2">
              <v-col cols="12" md="6">
                <v-combobox v-model="config.pansou_channels" label="频道白名单" variant="outlined" density="comfortable"
                            chips multiple closable-chips hide-details
                            hint="留空表示不限制频道" persistent-hint />
              </v-col>
              <v-col cols="12" md="6">
                <v-combobox v-model="config.quality_prefer" label="画质偏好" variant="outlined" density="comfortable"
                            chips multiple closable-chips hide-details
                            :items="['4K', '1080P', '720P']" hint="靠前者优先" persistent-hint />
              </v-col>
            </v-row>
            <v-row dense class="mt-2">
              <v-col cols="12">
                <v-switch v-model="config.strict_quality" label="画质不降级" color="primary" inset hide-details
                          hint="已有 4K 时不再用 1080P 补集，避免同一部剧画质混杂" persistent-hint />
              </v-col>
            </v-row>
          </v-card-text>
        </v-card>
      </v-window-item>

      <!-- 网盘 -->
      <v-window-item value="netdisk">
        <v-card variant="outlined" class="mb-3">
          <v-card-item>
            <v-card-title class="text-subtitle-1">115 账号与转存</v-card-title>
          </v-card-item>
          <v-card-text>
            <v-row dense>
              <v-col cols="12">
                <v-text-field v-model="config.p115_cookie" label="115 Cookie *" variant="outlined" density="comfortable"
                              :type="showCookie ? 'text' : 'password'"
                              :append-inner-icon="showCookie ? 'mdi-eye-off' : 'mdi-eye'"
                              @click:append-inner="showCookie = !showCookie"
                              hint="浏览器登录 115 后从开发者工具复制" persistent-hint />
              </v-col>
            </v-row>
            <v-row dense class="mt-2">
              <v-col cols="12" md="6">
                <v-text-field v-model="config.transfer_root" label="转存根目录" variant="outlined" density="comfortable"
                              placeholder="/电影/美剧" hint="115 内路径" persistent-hint />
              </v-col>
              <v-col cols="6" md="3">
                <v-text-field v-model.number="config.max_transfer_per_run" label="单轮转存上限" type="number"
                              variant="outlined" density="comfortable" />
              </v-col>
              <v-col cols="6" md="3">
                <v-switch v-model="config.enable_offline" label="无源时离线" color="primary" inset hide-details
                          hint="需 115 会员" persistent-hint />
              </v-col>
            </v-row>
          </v-card-text>
        </v-card>
      </v-window-item>

      <!-- STRM -->
      <v-window-item value="strm">
        <v-card variant="outlined" class="mb-3">
          <v-card-item>
            <v-card-title class="text-subtitle-1">STRM 与媒体库</v-card-title>
          </v-card-item>
          <v-card-text>
            <v-row dense>
              <v-col cols="12" md="4">
                <v-text-field v-model="config.strm_local_root" label="STRM 根目录" variant="outlined"
                              density="comfortable" placeholder="/library" />
              </v-col>
              <v-col cols="12" md="4">
                <v-text-field v-model="config.moviepilot_address" label="MoviePilot 地址 *" variant="outlined"
                              density="comfortable" placeholder="http://your-host:port" />
              </v-col>
              <v-col cols="12" md="4">
                <v-text-field v-model="config.mediaserver_name" label="媒体服务器名称" variant="outlined"
                              density="comfortable" hint="留空则跳过刷新" persistent-hint />
              </v-col>
            </v-row>
          </v-card-text>
        </v-card>

        <v-card variant="outlined">
          <v-card-item>
            <template #prepend>
              <v-icon color="primary">mdi-swap-horizontal</v-icon>
            </template>
            <v-card-title class="text-subtitle-1">路径映射</v-card-title>
            <v-card-subtitle class="text-caption">
              本地目录与 115 目录一一对应，STRM 会写到对应的本地目录
            </v-card-subtitle>
            <template #append>
              <v-btn size="small" variant="tonal" color="primary" prepend-icon="mdi-plus"
                     :disabled="mappings.length >= 8" @click="addMapping">
                添加
              </v-btn>
            </template>
          </v-card-item>
          <v-card-text>
            <v-row v-for="(m, i) in mappings" :key="i" align="center" class="mb-1">
              <v-col cols="12" sm="5">
                <v-text-field v-model="m.local" :label="`本地目录 ${i + 1}`" variant="outlined" density="comfortable"
                              placeholder="/library/美剧" hide-details />
              </v-col>
              <v-col cols="12" sm="1" class="text-center">
                <v-icon color="primary">mdi-arrow-left-right-bold</v-icon>
              </v-col>
              <v-col cols="12" sm="5">
                <v-text-field v-model="m.cloud" :label="`115 目录 ${i + 1}`" variant="outlined" density="comfortable"
                              placeholder="/电影/美剧" hide-details />
              </v-col>
              <v-col cols="12" sm="1" class="text-right">
                <v-btn icon variant="text" color="error" size="small" @click="removeMapping(i)">
                  <v-icon>mdi-delete-outline</v-icon>
                </v-btn>
              </v-col>
            </v-row>
            <div v-if="!mappings.length" class="text-caption text-medium-emphasis">
              还没有映射，点右上角「添加」
            </div>
          </v-card-text>
        </v-card>
      </v-window-item>
    </v-window>

    <!-- 底部操作 -->
    <v-card class="mt-4" variant="flat">
      <v-card-actions>
        <v-btn variant="text" @click="resetConfig">恢复初始值</v-btn>
        <v-spacer />
        <v-btn variant="text" @click="$emit('close')">关闭</v-btn>
        <v-btn color="primary" variant="flat" :loading="saving" @click="saveConfig">保存</v-btn>
      </v-card-actions>
    </v-card>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, watch } from 'vue'

const props = defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['save', 'close'])

const tabs = [
  { key: 'basic', title: '基础', icon: 'mdi-cog-outline' },
  { key: 'search', title: '搜索', icon: 'mdi-magnify' },
  { key: 'netdisk', title: '网盘', icon: 'mdi-cloud-outline' },
  { key: 'strm', title: 'STRM', icon: 'mdi-file-link-outline' },
]

const tab = ref('basic')
const saving = ref(false)
const error = ref(null)
const showCookie = ref(false)

const defaultConfig = {
  enabled: true,
  notify: false,
  cron: '0 */2 * * *',
  dry_run: false,
  pansou_url: '',
  pansou_channels: [],
  pansou_result_limit: 30,
  pansou_timeout: 45,
  quality_prefer: ['4K', '1080P'],
  strict_quality: false,
  p115_cookie: '',
  transfer_root: '/电影',
  enable_offline: true,
  max_transfer_per_run: 3,
  strm_local_root: '/library',
  path_mappings: '',
  moviepilot_address: '',
  mediaserver_name: '',
}

const config = reactive({ ...defaultConfig })
const mappings = ref([])

function loadFrom(initial) {
  Object.keys(defaultConfig).forEach((key) => {
    if (initial && key in initial && initial[key] !== null && initial[key] !== undefined) {
      config[key] = Array.isArray(defaultConfig[key])
        ? (Array.isArray(initial[key]) ? [...initial[key]] : String(initial[key] || '').split(',').map(s => s.trim()).filter(Boolean))
        : initial[key]
    }
  })
  // 映射：优先读 mapping_N，回退旧 path_mappings
  const list = []
  for (let i = 1; i <= 8; i += 1) {
    const local = (initial?.[`mapping_${i}_local`] || '').trim()
    const cloud = (initial?.[`mapping_${i}_cloud`] || '').trim()
    if (local || cloud) list.push({ local, cloud })
  }
  if (!list.length && initial?.path_mappings) {
    String(initial.path_mappings).split('\n').forEach((line) => {
      const [local, cloud] = line.split('#').map(s => (s || '').trim())
      if (local && cloud) list.push({ local, cloud })
    })
  }
  if (!list.length) list.push({ local: '', cloud: '' })
  mappings.value = list.slice(0, 8)
}

onMounted(() => loadFrom(props.initialConfig))
watch(() => props.initialConfig, (v) => loadFrom(v), { deep: true })

function addMapping() {
  if (mappings.value.length < 8) mappings.value.push({ local: '', cloud: '' })
}
function removeMapping(index) {
  mappings.value.splice(index, 1)
}
function resetConfig() {
  Object.assign(config, { ...defaultConfig })
  mappings.value = [{ local: '', cloud: '' }]
}

function saveConfig() {
  saving.value = true
  error.value = null
  try {
    const payload = { ...config }
    const clean = mappings.value.filter(m => m.local.trim() && m.cloud.trim())
    for (let i = 1; i <= 8; i += 1) {
      payload[`mapping_${i}_local`] = clean[i - 1]?.local.trim() || ''
      payload[`mapping_${i}_cloud`] = clean[i - 1]?.cloud.trim() || ''
    }
    payload.path_mappings = clean.map(m => `${m.local.trim()}#${m.cloud.trim()}`).join('\n')
    emit('save', payload)
  } catch (e) {
    error.value = String(e)
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.p115-config {
  width: 100%;
}
</style>

<template>
  <v-app>
    <v-app-bar color="primary" density="comfortable">
      <v-app-bar-title>115 订阅直连 · 配置预览</v-app-bar-title>
    </v-app-bar>
    <v-main>
      <v-container>
        <config-component :initial-config="initialConfig" @save="handleSave" @close="noop" />
        <v-snackbar v-model="snackbar" color="success" timeout="2000">已触发保存（预览模式）</v-snackbar>
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { ref } from 'vue'
import ConfigComponent from './components/Config.vue'

const initialConfig = ref({
  enabled: true,
  pansou_url: 'http://your-host:8899',
  transfer_root: '/电影/美剧',
  strm_local_root: '/library',
  moviepilot_address: 'http://your-host:1907',
  mediaserver_name: 'MP-Jellyfin',
  mapping_1_local: '/library/美剧',
  mapping_1_cloud: '/电影/美剧',
})
const snackbar = ref(false)
function handleSave(payload) {
  console.log('save', payload)
  snackbar.value = true
}
function noop() {}
</script>

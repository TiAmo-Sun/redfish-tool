<template>
  <div class="batch-query">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>批量查询</span>
          <el-switch
            v-model="useMock"
            active-text="模拟模式"
            inactive-text="真实请求"
            inline-prompt
          />
        </div>
      </template>
      
      <el-alert
        v-if="useMock"
        type="info"
        :closable="false"
        show-icon
        style="margin-bottom: 15px;"
      >
        模拟模式已启用，将返回模拟数据用于测试工具功能
      </el-alert>
      
      <el-form :model="form" label-width="100px">
        <el-form-item label="IP 列表">
          <el-input
            v-model="ipText"
            type="textarea"
            :rows="5"
            placeholder="输入多个 IP，支持逗号、空格、换行分隔&#10;例如:&#10;192.168.1.1&#10;192.168.1.2&#10;192.168.1.3"
          />
        </el-form-item>
        
        <el-form-item label="或上传文件">
          <el-upload
            :auto-upload="false"
            :show-file-list="false"
            accept=".txt,.csv"
            :on-change="handleFileUpload"
          >
            <el-button type="primary" plain>选择文件</el-button>
            <template #tip>
              <div class="el-upload__tip">支持 .txt 或 .csv 文件，每行一个 IP</div>
            </template>
          </el-upload>
        </el-form-item>
        
        <el-form-item label="API 路径" v-if="!useMock">
          <el-input v-model="form.path" />
        </el-form-item>
        
        <el-form-item label="已选参数">
          <div class="selected-params-display">
            <el-tag 
              v-for="param in form.params" 
              :key="param"
              class="param-tag"
            >
              {{ param }}
            </el-tag>
            <span v-if="!form.params?.length" class="no-params">
              未选择参数，请先在单次查询中选择
            </span>
          </div>
        </el-form-item>
        
        <el-form-item label="用户名" v-if="!useMock">
          <el-input v-model="form.username" />
        </el-form-item>
        
        <el-form-item label="密码" v-if="!useMock">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="executeBatch" :loading="loading">
            执行批量查询
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="results.length > 0" class="result-card">
      <template #header>
        <div class="result-header">
          <div>
            <span>查询结果 ({{ results.length }} 条)</span>
            <el-tag v-if="useMock" type="warning" size="small" style="margin-left: 10px;">模拟数据</el-tag>
          </div>
          <div class="export-buttons">
            <el-button size="small" @click="exportCSV">导出 CSV</el-button>
            <el-button size="small" @click="exportJSON">导出 JSON</el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="results" border stripe max-height="400">
        <el-table-column prop="ip" label="IP" width="150" fixed />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column
          v-for="param in form.params"
          :key="param"
          :prop="param"
          :label="param"
          min-width="150"
        >
          <template #default="{ row }">
            <span v-if="row[param] !== undefined && row[param] !== null">
              {{ formatValue(row[param]) }}
            </span>
            <span v-else class="empty-value">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="error" label="错误信息" min-width="200">
          <template #default="{ row }">
            <span v-if="row.error" class="error-text">{{ row.error }}</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { batchQuery } from '../api'

const ipText = ref('192.168.1.100\n192.168.1.101\n192.168.1.102\n192.168.1.103\n192.168.1.104')
const useMock = ref(true)
const form = ref({
  path: '',
  params: [],
  username: '',
  password: ''
})

const loading = ref(false)
const results = ref([])

onMounted(() => {
  const config = sessionStorage.getItem('redfish_config')
  if (config) {
    const parsed = JSON.parse(config)
    form.value.path = parsed.path || ''
    form.value.params = parsed.params || []
    form.value.username = parsed.username || ''
    form.value.password = parsed.password || ''
    useMock.value = parsed.useMock ?? true
  }
})

const parseIPs = (text) => {
  return text
    .split(/[,\s\n]+/)
    .map(ip => ip.trim())
    .filter(ip => ip && !ip.startsWith('#'))
}

const handleFileUpload = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    ipText.value = e.target.result
  }
  reader.readAsText(file.raw)
}

const executeBatch = async () => {
  const ips = parseIPs(ipText.value)
  
  if (ips.length === 0) {
    alert('请输入至少一个 IP 地址')
    return
  }
  
  if (!form.value.params?.length) {
    alert('请先在单次查询中选择参数')
    return
  }
  
  loading.value = true
  try {
    const response = await batchQuery({
      ips,
      path: form.value.path,
      params: form.value.params,
      username: form.value.username,
      password: form.value.password
    }, useMock.value)
    results.value = response.data.results
  } catch (error) {
    alert('批量查询失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const formatValue = (value) => {
  if (typeof value === 'object') {
    return JSON.stringify(value)
  }
  return String(value)
}

const exportCSV = () => {
  if (results.value.length === 0) return
  
  const headers = ['IP', '状态', ...form.value.params, '错误信息']
  const rows = results.value.map(row => [
    row.ip,
    row.status,
    ...form.value.params.map(p => formatValue(row[p] ?? '')),
    row.error || ''
  ])
  
  const csvContent = [
    headers.join(','),
    ...rows.map(row => row.map(cell => `"${String(cell).replace(/"/g, '""')}"`).join(','))
  ].join('\n')
  
  downloadFile(csvContent, 'result.csv', 'text/csv')
}

const exportJSON = () => {
  if (results.value.length === 0) return
  
  const jsonContent = JSON.stringify(results.value, null, 2)
  downloadFile(jsonContent, 'result.json', 'application/json')
}

const downloadFile = (content, filename, mimeType) => {
  const blob = new Blob([content], { type: mimeType + ';charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
.batch-query {
  max-width: 1200px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-card {
  margin-top: 20px;
}

.param-tag {
  margin: 2px;
}

.no-params {
  color: #909399;
  font-size: 13px;
}

.selected-params-display {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.export-buttons {
  display: flex;
  gap: 10px;
}

.empty-value {
  color: #C0C4CC;
}

.error-text {
  color: #F56C6C;
}
</style>

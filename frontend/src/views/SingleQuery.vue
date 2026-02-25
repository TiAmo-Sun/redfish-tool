<template>
  <div class="single-query">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>单次查询测试</span>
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
        <el-form-item label="IP 地址">
          <el-input v-model="form.ip" placeholder="例如: 192.168.1.100" />
        </el-form-item>
        
        <el-form-item label="API 路径" v-if="!useMock">
          <el-input 
            v-model="form.path" 
            placeholder="例如: https://{{ip}}/redfish/v1/Systems/1"
          />
          <div class="tip">使用 {{ip}} 作为 IP 占位符</div>
        </el-form-item>
        
        <el-form-item label="用户名" v-if="!useMock">
          <el-input v-model="form.username" />
        </el-form-item>
        
        <el-form-item label="密码" v-if="!useMock">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="executeQuery" :loading="loading">
            执行测试
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="responseData" class="result-card">
      <template #header>
        <div class="result-header">
          <span>查询结果</span>
          <el-tag v-if="hasError" type="danger">错误</el-tag>
          <el-tag v-else type="success">成功</el-tag>
          <el-tag v-if="useMock" type="warning" size="small">模拟数据</el-tag>
        </div>
      </template>
      
      <div v-if="hasError" class="error-message">
        {{ responseData.error }}
      </div>
      
      <div v-else>
        <JsonTree 
          :data="responseData" 
          :selected-paths="selectedPaths"
          @select="handleSelect"
        />
        
        <div class="selected-params" v-if="selectedPaths.length > 0">
          <el-divider>已选参数</el-divider>
          <el-tag 
            v-for="path in selectedPaths" 
            :key="path" 
            closable
            @close="removePath(path)"
            class="param-tag"
          >
            {{ path }}
          </el-tag>
        </div>
        
        <div class="actions">
          <el-button type="primary" @click="goToBatch">
            下一步：批量查询
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { testQuery } from '../api'
import JsonTree from '../components/JsonTree.vue'

const router = useRouter()

const useMock = ref(true)
const form = ref({
  ip: '192.168.1.100',
  path: 'https://{{ip}}/redfish/v1/Systems/1',
  username: '',
  password: ''
})

const loading = ref(false)
const responseData = ref(null)
const selectedPaths = ref([])

const hasError = computed(() => {
  return responseData.value && responseData.value.error
})

const executeQuery = async () => {
  loading.value = true
  try {
    const response = await testQuery(form.value, useMock.value)
    responseData.value = response.data
  } catch (error) {
    responseData.value = { error: error.message || '请求失败' }
  } finally {
    loading.value = false
  }
}

const handleSelect = (path, selected) => {
  if (selected) {
    if (!selectedPaths.value.includes(path)) {
      selectedPaths.value.push(path)
    }
  } else {
    const index = selectedPaths.value.indexOf(path)
    if (index > -1) {
      selectedPaths.value.splice(index, 1)
    }
  }
}

const removePath = (path) => {
  const index = selectedPaths.value.indexOf(path)
  if (index > -1) {
    selectedPaths.value.splice(index, 1)
  }
}

const goToBatch = () => {
  sessionStorage.setItem('redfish_config', JSON.stringify({
    path: form.value.path,
    params: selectedPaths.value,
    username: form.value.username,
    password: form.value.password,
    useMock: useMock.value
  }))
  router.push('/batch')
}
</script>

<style scoped>
.single-query {
  max-width: 1000px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.result-card {
  margin-top: 20px;
}

.tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.result-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.error-message {
  color: #F56C6C;
  padding: 10px;
  background-color: #fef0f0;
  border-radius: 4px;
}

.selected-params {
  margin-top: 20px;
}

.param-tag {
  margin: 5px;
}

.actions {
  margin-top: 20px;
  text-align: right;
}
</style>

<template>
  <div class="tree-node">
    <div class="node-content" :style="{ paddingLeft: (depth * 20) + 'px' }">
      <span class="expand-btn" v-if="node.type !== 'primitive'" @click="expanded = !expanded">
        {{ expanded ? '▼' : '▶' }}
      </span>
      <span class="expand-placeholder" v-else></span>
      
      <el-checkbox
        :model-value="isSelected"
        @change="handleSelect"
        size="small"
      />
      
      <span class="key" v-if="node.key !== ''">
        {{ node.key }}:
      </span>
      
      <span v-if="node.type === 'primitive'" class="value" :class="valueClass">
        {{ displayValue }}
      </span>
      
      <span v-else class="type-info">
        {{ typeInfo }}
      </span>
      
      <el-tooltip :content="node.path" placement="top">
        <span class="path-hint">{{ node.path }}</span>
      </el-tooltip>
    </div>
    
    <div v-if="expanded && node.children" class="children">
      <TreeNode
        v-for="(child, index) in node.children"
        :key="index"
        :node="child"
        :depth="depth + 1"
        :selected-paths="selectedPaths"
        @select="onChildSelect"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  node: {
    type: Object,
    required: true
  },
  depth: {
    type: Number,
    default: 0
  },
  selectedPaths: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['select'])

const expanded = ref(props.depth < 2)

const isSelected = computed(() => {
  return props.selectedPaths.includes(props.node.path)
})

const valueClass = computed(() => {
  const val = props.node.value
  if (val === null) return 'null'
  if (typeof val === 'string') return 'string'
  if (typeof val === 'number') return 'number'
  if (typeof val === 'boolean') return 'boolean'
  return ''
})

const displayValue = computed(() => {
  const val = props.node.value
  if (val === null) return 'null'
  if (typeof val === 'string') return `"${val}"`
  return String(val)
})

const typeInfo = computed(() => {
  if (props.node.type === 'array') {
    const len = props.node.children?.length || 0
    return `[${len}]`
  } else {
    const len = Object.keys(props.node.value || {}).length
    return `{${len}}`
  }
})

const handleSelect = (val) => {
  emit('select', props.node.path, val)
}

const onChildSelect = (path, selected) => {
  emit('select', path, selected)
}
</script>

<style scoped>
.tree-node {
  user-select: none;
}

.node-content {
  display: flex;
  align-items: center;
  padding: 2px 5px;
  border-radius: 3px;
}

.node-content:hover {
  background-color: #ECF5FF;
}

.expand-btn {
  width: 16px;
  cursor: pointer;
  font-size: 10px;
  color: #909399;
  flex-shrink: 0;
}

.expand-placeholder {
  width: 16px;
  flex-shrink: 0;
}

.key {
  color: #303133;
  font-weight: 500;
  margin-right: 5px;
}

.value {
  margin-left: 5px;
}

.value.string {
  color: #67C23A;
}

.value.number {
  color: #E6A23C;
}

.value.boolean {
  color: #409EFF;
}

.value.null {
  color: #909399;
}

.type-info {
  color: #909399;
  font-size: 12px;
  margin-left: 5px;
}

.path-hint {
  font-size: 11px;
  color: #C0C4CC;
  margin-left: 10px;
  cursor: pointer;
}

.children {
  border-left: 1px dashed #DCDFE6;
  margin-left: 8px;
}
</style>

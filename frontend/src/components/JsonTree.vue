<template>
  <div class="json-tree">
    <div class="tree-node" v-for="(item, index) in nodes" :key="index">
      <TreeNode
        :node="item"
        :selected-paths="selectedPaths"
        @select="onSelect"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import TreeNode from './TreeNode.vue'

const props = defineProps({
  data: {
    type: [Object, Array, String, Number, Boolean, null],
    default: null
  },
  selectedPaths: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['select'])

const onSelect = (path, selected) => {
  emit('select', path, selected)
}

const nodes = computed(() => {
  return buildNodes(props.data, '')
})

const buildNodes = (data, parentPath) => {
  if (data === null || data === undefined) {
    return [{ key: 'null', value: null, type: 'primitive', path: parentPath || '$' }]
  }
  
  if (typeof data !== 'object') {
    return [{ key: '', value: data, type: 'primitive', path: parentPath || '$' }]
  }
  
  const result = []
  const isArray = Array.isArray(data)
  
  for (const key in data) {
    const value = data[key]
    const currentPath = parentPath ? `${parentPath}.${key}` : `$.${key}`
    const valueType = typeof value
    
    if (value !== null && typeof value === 'object') {
      result.push({
        key,
        value,
        type: Array.isArray(value) ? 'array' : 'object',
        path: currentPath,
        children: buildNodes(value, currentPath)
      })
    } else {
      result.push({
        key,
        value,
        type: 'primitive',
        path: currentPath
      })
    }
  }
  
  return result
}
</script>

<style scoped>
.json-tree {
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
  line-height: 1.6;
  max-height: 500px;
  overflow-y: auto;
  border: 1px solid #EBEEF5;
  border-radius: 4px;
  padding: 10px;
  background-color: #FAFAFA;
}

.tree-node {
  margin: 2px 0;
}
</style>

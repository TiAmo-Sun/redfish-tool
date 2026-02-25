import { createRouter, createWebHistory } from 'vue-router'
import SingleQuery from '../views/SingleQuery.vue'
import BatchQuery from '../views/BatchQuery.vue'
import ExportScript from '../views/ExportScript.vue'

const routes = [
  { path: '/', redirect: '/single' },
  { path: '/single', name: 'SingleQuery', component: SingleQuery },
  { path: '/batch', name: 'BatchQuery', component: BatchQuery },
  { path: '/export', name: 'ExportScript', component: ExportScript }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

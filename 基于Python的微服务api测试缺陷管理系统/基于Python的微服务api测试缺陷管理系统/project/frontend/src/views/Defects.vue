<template>
  <div class="defects-page">
    <!-- Status Summary Cards -->
    <div class="stats-cards" style="grid-template-columns: repeat(4, 1fr);">
      <div class="stat-card">
        <div class="stat-icon blue"><el-icon :size="24"><Folder /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">新建</div>
          <div class="stat-value">{{ defectStats.new || 0 }}</div>
          <div class="stat-change">占比 {{ getPercentage('new') }}%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon orange"><el-icon :size="24"><Edit /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">处理中</div>
          <div class="stat-value">{{ defectStats.processing || 0 }}</div>
          <div class="stat-change">占比 {{ getPercentage('processing') }}%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><el-icon :size="24"><Clock /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">待验证</div>
          <div class="stat-value">{{ defectStats.pending_verification || 0 }}</div>
          <div class="stat-change">占比 {{ getPercentage('pending_verification') }}%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon purple"><el-icon :size="24"><CircleCheck /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">已关闭</div>
          <div class="stat-value">{{ defectStats.closed || 0 }}</div>
          <div class="stat-change">占比 {{ getPercentage('closed') }}%</div>
        </div>
      </div>
    </div>

    <!-- Filters -->
    <div class="card">
      <div class="filter-grid">
        <div class="filter-item">
          <label>项目</label>
          <el-select v-model="filters.project_id" placeholder="请选择项目" clearable @change="onProjectChange">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>严重程度</label>
          <el-select v-model="filters.severity" placeholder="请选择严重程度" clearable>
            <el-option label="严重" value="严重" />
            <el-option label="高" value="高" />
            <el-option label="中" value="中" />
            <el-option label="低" value="低" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>优先级</label>
          <el-select v-model="filters.priority" placeholder="请选择优先级" clearable>
            <el-option label="高" value="高" />
            <el-option label="中" value="中" />
            <el-option label="低" value="低" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>处理人</label>
          <el-select v-model="filters.assignee_id" placeholder="请选择处理人" clearable>
            <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.id" />
          </el-select>
        </div>
        <div class="filter-item" style="grid-column: span 2;">
          <label>关键词</label>
          <el-input v-model="filters.keyword" placeholder="请输入缺陷编号或标题" />
        </div>
        <div class="filter-actions">
          <el-button @click="resetFilters">重置</el-button>
          <el-button type="primary" @click="fetchDefects">查询</el-button>
        </div>
      </div>
    </div>

    <!-- Action Bar -->
    <div class="action-bar">
      <el-button type="primary" @click="openCreateDialog">+ 新建缺陷</el-button>
      <el-button @click="exportDefects"><el-icon><Download /></el-icon> 导出</el-button>
    </div>

    <!-- Table -->
    <div class="card">
      <el-table :data="defects" style="width: 100%" stripe>
        <el-table-column prop="defect_no" label="缺陷编号" width="160" />
        <el-table-column prop="title" label="缺陷标题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="module_name" label="所属模块" width="120" />
        <el-table-column prop="severity" label="严重程度" width="90" align="center">
          <template #default="{ row }">
            <span :class="['severity-tag', getSeverityClass(row.severity)]">{{ row.severity }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="70" align="center">
          <template #default="{ row }">
            <span :class="['severity-tag', getPriorityClass(row.priority)]">{{ row.priority }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="assignee" label="处理人" width="90" align="center">
          <template #default="{ row }">
            <div style="display: flex; align-items: center; gap: 4px; justify-content: center">
              <div style="width: 20px; height: 20px; border-radius: 50%; background: #dcdfe6;"></div>
              <span>{{ row.assignee }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="150" />
        <el-table-column label="操作" width="70" align="center">
          <template #default="{ row }">
            <el-link type="primary" @click="$router.push(`/defects/${row.id}`)">查看</el-link>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="sizes, prev, pager, next, jumper"
          @current-change="fetchDefects"
          @size-change="fetchDefects"
        />
      </div>
    </div>

    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建缺陷" width="600px">
      <el-form :model="defectForm" label-width="80px">
        <el-form-item label="缺陷标题"><el-input v-model="defectForm.title" /></el-form-item>
        <el-form-item label="严重程度">
          <el-select v-model="defectForm.severity" style="width: 100%">
            <el-option label="严重" value="严重" /><el-option label="高" value="高" />
            <el-option label="中" value="中" /><el-option label="低" value="低" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="defectForm.priority" style="width: 100%">
            <el-option label="高" value="高" /><el-option label="中" value="中" /><el-option label="低" value="低" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属项目">
          <el-select v-model="defectForm.project_id" style="width: 100%" @change="onFormProjectChange">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属模块">
          <el-select v-model="defectForm.module_id" style="width: 100%">
            <el-option v-for="m in formModuleList" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="指派给">
          <el-select v-model="defectForm.assignee_id" style="width: 100%">
            <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="defectForm.description" type="textarea" rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { defectApi, projectApi, moduleApi, authApi } from '@/api'
import { ElMessage } from 'element-plus'
import { Folder, Edit, Clock, CircleCheck, Download } from '@element-plus/icons-vue'

const route = useRoute()
const defects = ref([])
const defectStats = ref({})
const projectList = ref([])
const allModuleList = ref([])
const formModuleList = ref([])
const userList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const showCreateDialog = ref(false)

const filters = reactive({ project_id: null, severity: '', priority: '', assignee_id: null, keyword: '' })
const defectForm = reactive({
  title: '', severity: '高', priority: '高', project_id: null, module_id: null,
  assignee_id: null, description: ''
})

function getSeverityClass(s) { return { '严重': 'critical', '高': 'high', '中': 'medium', '低': 'low' }[s] || '' }
function getPriorityClass(p) { return { '高': 'high', '中': 'medium', '低': 'low' }[p] || '' }
function getStatusType(s) {
  return { '新建': 'success', '处理中': 'warning', '待验证': '', '已关闭': 'info', '已分配': 'warning' }[s] || ''
}

function getPercentage(key) {
  const statsTotal = (defectStats.value.new || 0) + (defectStats.value.processing || 0) +
    (defectStats.value.pending_verification || 0) + (defectStats.value.closed || 0)
  if (!statsTotal) return '0.0'
  return ((defectStats.value[key] || 0) / statsTotal * 100).toFixed(1)
}

function onProjectChange() {
  filters.module_id = null
}

function onFormProjectChange() {
  defectForm.module_id = null
  if (defectForm.project_id) {
    formModuleList.value = allModuleList.value.filter(m => m.project_id === defectForm.project_id)
  } else {
    formModuleList.value = allModuleList.value
  }
}

async function fetchDefects() {
  try {
    const res = await defectApi.list({
      page: currentPage.value, page_size: pageSize.value,
      project_id: filters.project_id || undefined,
      severity: filters.severity || undefined,
      priority: filters.priority || undefined,
      assignee_id: filters.assignee_id || undefined,
      keyword: filters.keyword || undefined
    })
    defects.value = res.items
    total.value = res.total
  } catch (e) {}
}

async function fetchStats() {
  try { defectStats.value = await defectApi.getStats() } catch (e) {}
}

function resetFilters() {
  Object.assign(filters, { project_id: null, severity: '', priority: '', assignee_id: null, keyword: '' })
  fetchDefects()
}

function openCreateDialog() {
  defectForm.title = ''
  defectForm.severity = '高'
  defectForm.priority = '高'
  defectForm.project_id = null
  defectForm.module_id = null
  defectForm.assignee_id = null
  defectForm.description = ''
  formModuleList.value = allModuleList.value

  // Check if coming from execution detail with pre-filled data
  if (route.query.create === 'true') {
    defectForm.title = route.query.title || ''
    defectForm.description = route.query.description || ''
  }
  showCreateDialog.value = true
}

async function handleCreate() {
  try {
    await defectApi.create(defectForm)
    ElMessage.success('缺陷创建成功')
    showCreateDialog.value = false
    fetchDefects()
    fetchStats()
  } catch (e) {}
}

function exportDefects() {
  const dataStr = JSON.stringify(defects.value, null, 2)
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'defects_export.json'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

onMounted(async () => {
  fetchDefects()
  fetchStats()
  try {
    const res = await projectApi.list({ page: 1, page_size: 100 })
    projectList.value = res.items
  } catch (e) {}
  try {
    const res = await moduleApi.list({ page: 1, page_size: 100 })
    allModuleList.value = res.items
    formModuleList.value = res.items
  } catch (e) {}
  try {
    const res = await authApi.getUsers()
    userList.value = Array.isArray(res) ? res : (res.items || [])
  } catch (e) {}

  // Auto-open create dialog if query param is set
  if (route.query.create === 'true') {
    openCreateDialog()
  }
})
</script>

<style lang="scss" scoped>
.filter-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;
  .filter-item {
    display: flex; flex-direction: column; gap: 6px;
    label { font-size: 13px; color: #606266; }
  }
  .filter-actions { grid-column: span 4; display: flex; justify-content: flex-end; gap: 8px; }
}
.action-bar { display: flex; gap: 12px; margin: 16px 0; }
.pagination-bar {
  display: flex; align-items: center; margin-top: 16px; gap: 16px;
  .total-text { font-size: 13px; color: #606266; }
}
</style>

<template>
  <div class="projects-page">
    <!-- Search Filters -->
    <div class="card">
      <div class="filter-row">
        <div class="filter-item">
          <label>项目名称</label>
          <el-input v-model="filters.name" placeholder="请输入项目名称" :prefix-icon="Search" clearable />
        </div>
        <div class="filter-item">
          <label>状态</label>
          <el-select v-model="filters.status" placeholder="全部状态" clearable>
            <el-option label="全部状态" value="" />
            <el-option label="进行中" value="进行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已暂停" value="已暂停" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>负责人</label>
          <el-select v-model="filters.owner" placeholder="全部负责人" clearable>
            <el-option label="全部负责人" value="" />
            <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.username" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>创建时间</label>
          <el-date-picker v-model="filters.dateRange" type="daterange" start-placeholder="开始日期"
            end-placeholder="结束日期" value-format="YYYY-MM-DD" />
        </div>
        <div class="filter-actions">
          <el-button type="primary" @click="fetchProjects">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </div>
      </div>
    </div>

    <!-- Action Bar -->
    <div class="action-bar">
      <el-button type="primary" @click="showCreateDialog = true">
        <el-icon><Plus /></el-icon> 新建项目
      </el-button>
      <el-button @click="exportProjects">
        <el-icon><Upload /></el-icon> 导出
      </el-button>
    </div>

    <!-- Table -->
    <div class="card">
      <el-table :data="projects" style="width: 100%" stripe>
        <el-table-column prop="name" label="项目名称" min-width="150" />
        <el-table-column prop="owner" label="负责人" width="100" align="center" />
        <el-table-column prop="module_count" label="模块数" width="80" align="center" />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" align="center" />
        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-link type="primary" @click="viewProject(row)">查看</el-link>
            <el-divider direction="vertical" />
            <el-link type="primary" @click="editProject(row)">编辑</el-link>
            <el-divider direction="vertical" />
            <el-link type="danger" @click="deleteProject(row)">删除</el-link>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
      <div class="pagination-bar">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="sizes, prev, pager, next, jumper"
          @current-change="fetchProjects"
          @size-change="fetchProjects"
        />
      </div>
    </div>

    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建项目" width="500px">
      <el-form :model="projectForm" label-width="80px">
        <el-form-item label="项目名称">
          <el-input v-model="projectForm.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input v-model="projectForm.description" type="textarea" rows="3" placeholder="请输入项目描述" />
        </el-form-item>
        <el-form-item label="项目状态">
          <el-select v-model="projectForm.status" style="width: 100%">
            <el-option label="进行中" value="进行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已暂停" value="已暂停" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确定</el-button>
      </template>
    </el-dialog>

    <!-- View Detail Dialog -->
    <el-dialog v-model="showViewDialog" title="项目详情" width="550px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="项目名称">{{ viewData.name }}</el-descriptions-item>
        <el-descriptions-item label="负责人">{{ viewData.owner }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(viewData.status)" size="small">{{ viewData.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="模块数">{{ viewData.module_count }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ viewData.created_at }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ viewData.updated_at }}</el-descriptions-item>
        <el-descriptions-item label="项目描述" :span="2">{{ viewData.description || '暂无描述' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="showViewDialog = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑项目" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="项目名称">
          <el-input v-model="editForm.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input v-model="editForm.description" type="textarea" rows="3" placeholder="请输入项目描述" />
        </el-form-item>
        <el-form-item label="项目状态">
          <el-select v-model="editForm.status" style="width: 100%">
            <el-option label="进行中" value="进行中" />
            <el-option label="已完成" value="已完成" />
            <el-option label="已暂停" value="已暂停" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { projectApi, authApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus, Upload } from '@element-plus/icons-vue'

const projects = ref([])
const userList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const showCreateDialog = ref(false)
const showViewDialog = ref(false)
const showEditDialog = ref(false)
const viewData = ref({})
const editingId = ref(null)

const filters = reactive({
  name: '',
  status: '',
  owner: '',
  dateRange: null
})

const projectForm = reactive({
  name: '',
  description: '',
  status: '进行中'
})

const editForm = reactive({
  name: '',
  description: '',
  status: '进行中'
})

function getStatusType(status) {
  const map = { '进行中': 'primary', '已完成': 'success', '已暂停': 'danger' }
  return map[status] || 'info'
}

async function fetchProjects() {
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      name: filters.name || undefined,
      status: filters.status || undefined
    }
    const res = await projectApi.list(params)
    projects.value = res.items
    total.value = res.total
  } catch (e) {}
}

async function fetchUsers() {
  try {
    const res = await authApi.getUsers()
    userList.value = Array.isArray(res) ? res : (res.items || [])
  } catch (e) {}
}

function resetFilters() {
  filters.name = ''
  filters.status = ''
  filters.owner = ''
  filters.dateRange = null
  fetchProjects()
}

async function handleCreate() {
  try {
    await projectApi.create(projectForm)
    ElMessage.success('项目创建成功')
    showCreateDialog.value = false
    projectForm.name = ''
    projectForm.description = ''
    projectForm.status = '进行中'
    fetchProjects()
  } catch (e) {}
}

async function viewProject(row) {
  try {
    const data = await projectApi.get(row.id)
    viewData.value = data
    showViewDialog.value = true
  } catch (e) {
    viewData.value = row
    showViewDialog.value = true
  }
}

function editProject(row) {
  editingId.value = row.id
  editForm.name = row.name
  editForm.description = row.description || ''
  editForm.status = row.status
  showEditDialog.value = true
}

async function handleEdit() {
  try {
    await projectApi.update(editingId.value, editForm)
    ElMessage.success('项目更新成功')
    showEditDialog.value = false
    fetchProjects()
  } catch (e) {}
}

async function deleteProject(row) {
  await ElMessageBox.confirm('确定删除该项目？', '提示', { type: 'warning' })
  try {
    await projectApi.delete(row.id)
    ElMessage.success('删除成功')
    fetchProjects()
  } catch (e) {}
}

function exportProjects() {
  const dataStr = JSON.stringify(projects.value, null, 2)
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'projects_export.json'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

onMounted(() => {
  fetchProjects()
  fetchUsers()
})
</script>

<style lang="scss" scoped>
.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: flex-end;

  .filter-item {
    display: flex;
    flex-direction: column;
    gap: 6px;

    label {
      font-size: 13px;
      color: #606266;
    }
  }

  .filter-actions {
    display: flex;
    gap: 8px;
    margin-left: auto;
  }
}

.action-bar {
  display: flex;
  gap: 12px;
  margin: 16px 0;
}

.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  margin-top: 16px;
  gap: 16px;

  .total-text {
    font-size: 13px;
    color: #606266;
  }
}
</style>

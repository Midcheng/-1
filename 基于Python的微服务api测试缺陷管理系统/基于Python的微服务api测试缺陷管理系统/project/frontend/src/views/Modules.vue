<template>
  <div class="modules-page">
    <!-- Filter -->
    <div class="card">
      <div class="filter-row">
        <div class="filter-item">
          <label>所属项目</label>
          <el-select v-model="filters.project_id" placeholder="请选择项目" clearable style="width: 300px">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </div>
        <div class="filter-item">
          <el-input v-model="filters.name" placeholder="请输入模块名称" :prefix-icon="Search" style="width: 200px" />
        </div>
        <el-button type="primary" @click="fetchModules">搜索</el-button>
        <el-button @click="showCreateDialog = true" style="margin-left: auto">+ 新建模块</el-button>
      </div>
    </div>

    <!-- Module List -->
    <div class="card">
      <div class="card-title">模块列表</div>
      <el-table :data="modules" style="width: 100%">
        <el-table-column label="模块名称" min-width="150">
          <template #default="{ row }">
            <div class="module-name-cell">
              <div class="module-icon" :style="{ background: getModuleColor(row.id) }">
                <el-icon><User /></el-icon>
              </div>
              <span class="module-name">{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="api_prefix" label="接口前缀" width="140" />
        <el-table-column label="负责人" width="120">
          <template #default="{ row }">
            <div class="manager-cell">
              <div class="mini-avatar"></div>
              <span>{{ row.manager }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="case_count" label="用例数" width="80" align="center" />
        <el-table-column prop="defect_count" label="缺陷数" width="80" align="center">
          <template #default="{ row }">
            <span style="color: #e6a23c; font-weight: 500">{{ row.defect_count }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center">
          <template #default="{ row }">
            <el-link type="primary" @click="editModule(row)">编辑</el-link>
            <el-divider direction="vertical" />
            <el-link type="danger" @click="deleteModule(row)">删除</el-link>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="currentPage"
          :total="total"
          :page-size="pageSize"
          layout="prev, pager, next, sizes"
          @current-change="fetchModules"
        />
      </div>
    </div>

    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建模块" width="500px">
      <el-form :model="moduleForm" label-width="80px">
        <el-form-item label="所属项目">
          <el-select v-model="moduleForm.project_id" style="width: 100%">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="模块名称">
          <el-input v-model="moduleForm.name" placeholder="请输入模块名称" />
        </el-form-item>
        <el-form-item label="接口前缀">
          <el-input v-model="moduleForm.api_prefix" placeholder="如 /auth" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="moduleForm.remark" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确定</el-button>
      </template>
    </el-dialog>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑模块" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="所属项目">
          <el-select v-model="editForm.project_id" style="width: 100%">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="模块名称">
          <el-input v-model="editForm.name" placeholder="请输入模块名称" />
        </el-form-item>
        <el-form-item label="接口前缀">
          <el-input v-model="editForm.api_prefix" placeholder="如 /auth" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="editForm.remark" type="textarea" />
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
import { moduleApi, projectApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, User } from '@element-plus/icons-vue'

const modules = ref([])
const projectList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const showCreateDialog = ref(false)
const showEditDialog = ref(false)
const editingId = ref(null)

const filters = reactive({ project_id: null, name: '' })
const moduleForm = reactive({ project_id: null, name: '', api_prefix: '', remark: '' })
const editForm = reactive({ project_id: null, name: '', api_prefix: '', remark: '' })

const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c', '#9b59b6']
function getModuleColor(id) { return colors[id % colors.length] }

async function fetchModules() {
  try {
    const res = await moduleApi.list({
      page: currentPage.value,
      page_size: pageSize.value,
      project_id: filters.project_id || undefined,
      name: filters.name || undefined
    })
    modules.value = res.items
    total.value = res.total
  } catch (e) {}
}

async function fetchProjects() {
  try {
    const res = await projectApi.list({ page: 1, page_size: 100 })
    projectList.value = res.items
  } catch (e) {}
}

async function handleCreate() {
  try {
    await moduleApi.create(moduleForm)
    ElMessage.success('模块创建成功')
    showCreateDialog.value = false
    moduleForm.name = ''
    moduleForm.api_prefix = ''
    moduleForm.remark = ''
    fetchModules()
  } catch (e) {}
}

function editModule(row) {
  editingId.value = row.id
  editForm.project_id = row.project_id
  editForm.name = row.name
  editForm.api_prefix = row.api_prefix || ''
  editForm.remark = row.remark || ''
  showEditDialog.value = true
}

async function handleEdit() {
  try {
    await moduleApi.update(editingId.value, editForm)
    ElMessage.success('模块更新成功')
    showEditDialog.value = false
    fetchModules()
  } catch (e) {}
}

async function deleteModule(row) {
  await ElMessageBox.confirm('确定删除该模块？', '提示', { type: 'warning' })
  try {
    await moduleApi.delete(row.id)
    ElMessage.success('删除成功')
    fetchModules()
  } catch (e) {}
}

onMounted(() => {
  fetchProjects()
  fetchModules()
})
</script>

<style lang="scss" scoped>
.filter-row {
  display: flex;
  align-items: flex-end;
  gap: 16px;

  .filter-item {
    display: flex;
    flex-direction: column;
    gap: 6px;

    label { font-size: 13px; color: #606266; }
  }
}

.module-name-cell {
  display: flex;
  align-items: center;
  gap: 12px;

  .module-icon {
    width: 36px;
    height: 36px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
  }

  .module-name { font-weight: 500; }
}

.manager-cell {
  display: flex;
  align-items: center;
  gap: 8px;

  .mini-avatar {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #dcdfe6;
  }
}

.pagination-bar {
  display: flex;
  align-items: center;
  margin-top: 16px;
  gap: 16px;

  .total-text { font-size: 13px; color: #606266; }
}
</style>

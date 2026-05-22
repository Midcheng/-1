<template>
  <div class="testcases-page">
    <!-- Filters -->
    <div class="card">
      <div class="filter-row">
        <div class="filter-item">
          <label>项目</label>
          <el-select v-model="filters.project_id" placeholder="全部项目" clearable @change="onProjectChange">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>模块</label>
          <el-select v-model="filters.module_id" placeholder="全部模块" clearable>
            <el-option v-for="m in filteredModuleList" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>请求方法</label>
          <el-select v-model="filters.http_method" placeholder="全部方法" clearable>
            <el-option label="全部方法" value="" />
            <el-option label="GET" value="GET" />
            <el-option label="POST" value="POST" />
            <el-option label="PUT" value="PUT" />
            <el-option label="DELETE" value="DELETE" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>关键字</label>
          <el-input v-model="filters.keyword" placeholder="用例名称 / 接口地址" style="width: 200px" />
        </div>
        <div class="filter-actions">
          <el-button type="primary" @click="fetchCases">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </div>
      </div>
    </div>

    <!-- Action Bar -->
    <div class="action-bar">
      <el-button type="primary" @click="openCreateDialog" style="float: right">
        + 新增用例
      </el-button>
    </div>

    <!-- Table -->
    <div class="card">
      <el-table :data="cases" style="width: 100%" stripe>
        <el-table-column prop="case_no" label="用例编号" width="160" />
        <el-table-column prop="name" label="用例名称" min-width="150" />
        <el-table-column prop="http_method" label="请求方法" width="100" align="center">
          <template #default="{ row }">
            <span :class="['method-tag', row.http_method.toLowerCase()]">{{ row.http_method }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="api_endpoint" label="接口地址" min-width="180" />
        <el-table-column prop="expected_result" label="预期结果" min-width="200" show-overflow-tooltip />
        <el-table-column prop="last_result" label="最近执行结果" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.last_result === '通过' ? 'success' : row.last_result === '失败' ? 'danger' : 'info'" size="small">
              {{ row.last_result || '未执行' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" align="center">
          <template #default="{ row }">
            <el-link type="primary" @click="viewCase(row)">查看</el-link>
            <el-divider direction="vertical" />
            <el-link type="primary" @click="editCase(row)">编辑</el-link>
            <el-divider direction="vertical" />
            <el-link type="success" @click="executeCase(row)">执行</el-link>
            <el-divider direction="vertical" />
            <el-dropdown trigger="click" @command="(cmd) => handleMore(cmd, row)">
              <el-link type="info">更多</el-link>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="delete">删除</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <span class="total-text">共 {{ total }} 条</span>
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="sizes, prev, pager, next, jumper"
          @current-change="fetchCases"
          @size-change="fetchCases"
        />
      </div>
    </div>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="showCreateDialog" :title="isEditing ? '编辑用例' : '新增接口测试用例'" width="600px">
      <el-form :model="caseForm" label-width="90px">
        <el-form-item label="用例名称">
          <el-input v-model="caseForm.name" placeholder="请输入用例名称" />
        </el-form-item>
        <el-form-item label="所属项目">
          <el-select v-model="caseForm.project_id" style="width: 100%" @change="onFormProjectChange">
            <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属模块">
          <el-select v-model="caseForm.module_id" style="width: 100%">
            <el-option v-for="m in formModuleList" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="请求方法">
          <el-select v-model="caseForm.http_method" style="width: 100%">
            <el-option label="GET" value="GET" />
            <el-option label="POST" value="POST" />
            <el-option label="PUT" value="PUT" />
            <el-option label="DELETE" value="DELETE" />
          </el-select>
        </el-form-item>
        <el-form-item label="接口地址">
          <el-input v-model="caseForm.api_endpoint" placeholder="/api/v1/..." />
        </el-form-item>
        <el-form-item label="预期状态码">
          <el-input v-model.number="caseForm.expected_status_code" placeholder="200" />
        </el-form-item>
        <el-form-item label="预期结果">
          <el-input v-model="caseForm.expected_result" type="textarea" rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSave">{{ isEditing ? '保存' : '保存用例' }}</el-button>
      </template>
    </el-dialog>

    <!-- View Detail Dialog -->
    <el-dialog v-model="showViewDialog" title="用例详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="用例编号">{{ viewData.case_no }}</el-descriptions-item>
        <el-descriptions-item label="用例名称">{{ viewData.name }}</el-descriptions-item>
        <el-descriptions-item label="请求方法">{{ viewData.http_method }}</el-descriptions-item>
        <el-descriptions-item label="接口地址">{{ viewData.api_endpoint }}</el-descriptions-item>
        <el-descriptions-item label="预期状态码">{{ viewData.expected_status_code }}</el-descriptions-item>
        <el-descriptions-item label="最近执行结果">
          <el-tag :type="viewData.last_result === '通过' ? 'success' : viewData.last_result === '失败' ? 'danger' : 'info'" size="small">
            {{ viewData.last_result || '未执行' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="预期结果" :span="2">{{ viewData.expected_result || '暂无' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ viewData.created_at }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ viewData.updated_at }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="showViewDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { testCaseApi, projectApi, moduleApi, executionApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const cases = ref([])
const projectList = ref([])
const allModuleList = ref([])
const formModuleList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const showCreateDialog = ref(false)
const showViewDialog = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const viewData = ref({})

const filters = reactive({ project_id: null, module_id: null, http_method: '', keyword: '' })
const caseForm = reactive({
  name: '', project_id: null, module_id: null,
  http_method: 'GET', api_endpoint: '', expected_status_code: 200, expected_result: ''
})

const filteredModuleList = computed(() => {
  if (!filters.project_id) return allModuleList.value
  return allModuleList.value.filter(m => m.project_id === filters.project_id)
})

function onProjectChange() {
  filters.module_id = null
}

function onFormProjectChange() {
  caseForm.module_id = null
  if (caseForm.project_id) {
    formModuleList.value = allModuleList.value.filter(m => m.project_id === caseForm.project_id)
  } else {
    formModuleList.value = allModuleList.value
  }
}

async function fetchCases() {
  try {
    const res = await testCaseApi.list({
      page: currentPage.value, page_size: pageSize.value,
      project_id: filters.project_id || undefined,
      module_id: filters.module_id || undefined,
      http_method: filters.http_method || undefined,
      keyword: filters.keyword || undefined
    })
    cases.value = res.items
    total.value = res.total
  } catch (e) {}
}

function resetFilters() {
  Object.assign(filters, { project_id: null, module_id: null, http_method: '', keyword: '' })
  fetchCases()
}

function openCreateDialog() {
  isEditing.value = false
  editingId.value = null
  caseForm.name = ''
  caseForm.project_id = null
  caseForm.module_id = null
  caseForm.http_method = 'GET'
  caseForm.api_endpoint = ''
  caseForm.expected_status_code = 200
  caseForm.expected_result = ''
  formModuleList.value = allModuleList.value
  showCreateDialog.value = true
}

async function viewCase(row) {
  try {
    const data = await testCaseApi.get(row.id)
    viewData.value = data
  } catch (e) {
    viewData.value = row
  }
  showViewDialog.value = true
}

function editCase(row) {
  isEditing.value = true
  editingId.value = row.id
  caseForm.name = row.name
  caseForm.project_id = row.project_id
  caseForm.module_id = row.module_id
  caseForm.http_method = row.http_method
  caseForm.api_endpoint = row.api_endpoint
  caseForm.expected_status_code = row.expected_status_code
  caseForm.expected_result = row.expected_result || ''
  formModuleList.value = allModuleList.value.filter(m => m.project_id === row.project_id)
  showCreateDialog.value = true
}

async function executeCase(row) {
  try {
    await ElMessageBox.confirm(`确定执行用例 "${row.name}" ？`, '执行确认', { type: 'info' })
    // Simulate execution - randomly pass or fail
    const passed = Math.random() > 0.3
    const executionData = {
      case_id: row.id,
      result: passed ? '通过' : '失败',
      response_time: Math.floor(Math.random() * 800) + 100,
      actual_status_code: passed ? (row.expected_status_code || 200) : 500,
      request_method: row.http_method,
      request_url: row.api_endpoint,
    }
    await executionApi.create(executionData)
    ElMessage.success(`执行完成：${passed ? '通过' : '失败'}`)
    fetchCases()
  } catch (e) {
    if (e !== 'cancel') {
      // error already handled by interceptor
    }
  }
}

async function handleMore(command, row) {
  if (command === 'delete') {
    await ElMessageBox.confirm('确定删除该用例？', '提示', { type: 'warning' })
    try {
      await testCaseApi.delete(row.id)
      ElMessage.success('删除成功')
      fetchCases()
    } catch (e) {}
  }
}

async function handleSave() {
  try {
    if (isEditing.value) {
      await testCaseApi.update(editingId.value, caseForm)
      ElMessage.success('用例更新成功')
    } else {
      await testCaseApi.create(caseForm)
      ElMessage.success('用例创建成功')
    }
    showCreateDialog.value = false
    fetchCases()
  } catch (e) {}
}

onMounted(async () => {
  fetchCases()
  try {
    const res = await projectApi.list({ page: 1, page_size: 100 })
    projectList.value = res.items
  } catch (e) {}
  try {
    const res = await moduleApi.list({ page: 1, page_size: 100 })
    allModuleList.value = res.items
    formModuleList.value = res.items
  } catch (e) {}
})
</script>

<style lang="scss" scoped>
.filter-row {
  display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end;
  .filter-item {
    display: flex; flex-direction: column; gap: 6px;
    label { font-size: 13px; color: #606266; }
  }
  .filter-actions { display: flex; gap: 8px; margin-left: auto; }
}
.action-bar { display: flex; justify-content: flex-end; margin: 16px 0; }
.pagination-bar {
  display: flex; align-items: center; margin-top: 16px; gap: 16px;
  .total-text { font-size: 13px; color: #606266; }
}
</style>

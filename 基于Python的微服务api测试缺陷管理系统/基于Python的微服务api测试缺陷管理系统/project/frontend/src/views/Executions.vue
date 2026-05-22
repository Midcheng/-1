<template>
  <div class="executions-page">
    <!-- Action Buttons -->
    <div class="top-actions">
      <el-button type="success" @click="showImportDrawer = true">
        <el-icon><Upload /></el-icon> 导入测试结果
      </el-button>
      <el-button type="primary" @click="showCreateDialog = true">+ 新建执行</el-button>
      <el-button :disabled="!selectedIds.length" @click="batchDelete">
        <el-icon><Delete /></el-icon> 批量删除
      </el-button>
      <el-button @click="exportExecutions"><el-icon><Download /></el-icon> 导出</el-button>
    </div>

    <!-- Filters -->
    <div class="card">
      <div class="filter-grid">
        <div class="filter-item">
          <label>执行编号</label>
          <el-input v-model="filters.execution_no" placeholder="请输入执行编号" />
        </div>
        <div class="filter-item">
          <label>用例名称</label>
          <el-input v-model="filters.case_name" placeholder="请输入用例名称" />
        </div>
        <div class="filter-item">
          <label>执行人</label>
          <el-select v-model="filters.executor" placeholder="请选择执行人" clearable>
            <el-option label="全部" value="" />
            <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.username" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>结果</label>
          <el-select v-model="filters.result" placeholder="请选择结果" clearable>
            <el-option label="全部" value="" />
            <el-option label="通过" value="通过" />
            <el-option label="失败" value="失败" />
          </el-select>
        </div>
        <div class="filter-item">
          <label>执行时间</label>
          <el-date-picker v-model="filters.dateRange" type="daterange"
            start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" />
        </div>
        <div class="filter-actions">
          <el-button @click="resetFilters">重置</el-button>
          <el-button type="primary" @click="fetchExecutions">查询</el-button>
        </div>
      </div>
    </div>

    <!-- Table -->
    <div class="card">
      <div class="table-header">共 {{ total }} 条</div>
      <el-table :data="executions" style="width: 100%" @selection-change="handleSelectionChange" @row-click="goToDetail">
        <el-table-column type="selection" width="40" />
        <el-table-column prop="execution_no" label="执行编号" width="170" />
        <el-table-column prop="case_name" label="用例名称" min-width="120" />
        <el-table-column prop="executor" label="执行人" width="90" />
        <el-table-column prop="result" label="结果" width="70" align="center">
          <template #default="{ row }">
            <el-tag :type="row.result === '通过' ? 'success' : 'danger'" size="small">{{ row.result }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="响应时间" width="90" align="center">
          <template #default="{ row }">
            {{ row.response_time ? row.response_time + ' ms' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="executed_at" label="执行时间" width="160" />
        <el-table-column label="关联缺陷" width="150">
          <template #default="{ row }">
            <el-link v-if="row.related_defect_no" type="primary" @click.stop="$router.push(`/defects/${row.related_defect_id}`)">{{ row.related_defect_no }}</el-link>
            <span v-else>-</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="prev, pager, next, sizes, jumper"
          @current-change="fetchExecutions"
          @size-change="fetchExecutions"
        />
      </div>
    </div>

    <!-- Create Execution Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建执行" width="500px">
      <el-form :model="createForm" label-width="90px">
        <el-form-item label="关联用例">
          <el-select v-model="createForm.case_id" placeholder="请选择用例" filterable style="width: 100%">
            <el-option v-for="c in caseList" :key="c.id" :label="`${c.case_no} - ${c.name}`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="执行结果">
          <el-select v-model="createForm.result" style="width: 100%">
            <el-option label="通过" value="通过" />
            <el-option label="失败" value="失败" />
          </el-select>
        </el-form-item>
        <el-form-item label="实际状态码">
          <el-input v-model.number="createForm.actual_status_code" placeholder="200" />
        </el-form-item>
        <el-form-item label="响应时间">
          <el-input v-model.number="createForm.response_time" placeholder="毫秒">
            <template #append>ms</template>
          </el-input>
        </el-form-item>
        <el-form-item label="响应内容">
          <el-input v-model="createForm.actual_response" type="textarea" rows="3" placeholder="实际响应内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateExecution">确定</el-button>
      </template>
    </el-dialog>

    <!-- Import Drawer -->
    <el-drawer v-model="showImportDrawer" title="导入测试结果" size="420px">
      <div class="import-panel">
        <el-alert type="info" :closable="false" style="margin-bottom: 16px">
          支持从 Postman、pytest 等工具导出的测试结果文件，系统将自动解析并生成执行记录。
        </el-alert>

        <h4>1. 上传结果文件</h4>
        <div class="upload-area">
          <el-upload
            drag
            action="#"
            :auto-upload="false"
            :on-change="handleFileChange"
            accept=".json,.xml,.csv"
          >
            <el-icon :size="40" color="#409eff"><Upload /></el-icon>
            <div class="upload-text">上传Postman/pytest结果文件</div>
            <div class="upload-hint">支持 json、xml、csv 格式，文件大小不超过 20MB</div>
            <el-button type="primary" size="small" style="margin-top: 12px">选择文件</el-button>
          </el-upload>
        </div>

        <h4>2. 选择导入配置</h4>
        <div class="config-item">
          <label>导入模板</label>
          <el-select v-model="importConfig.template" style="width: 100%">
            <el-option label="pytest-默认模板" value="pytest" />
            <el-option label="postman-默认模板" value="postman" />
          </el-select>
        </div>

        <h4>3. 执行选项</h4>
        <div class="config-item">
          <label>默认执行人</label>
          <el-select v-model="importConfig.executor" style="width: 100%">
            <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.username" />
          </el-select>
        </div>
        <div class="config-item">
          <label>项目</label>
          <el-input v-model="importConfig.project" placeholder="电商平台API项目" />
        </div>
        <div class="config-item">
          <label>执行时间</label>
          <el-date-picker v-model="importConfig.time" type="datetime" style="width: 100%" />
        </div>

        <div class="import-footer">
          <el-button @click="showImportDrawer = false">取消</el-button>
          <el-button type="primary" @click="handleImport">开始导入</el-button>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { executionApi, authApi, testCaseApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload, Delete, Download } from '@element-plus/icons-vue'

const router = useRouter()
const executions = ref([])
const userList = ref([])
const caseList = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const selectedIds = ref([])
const showImportDrawer = ref(false)
const showCreateDialog = ref(false)
const importFile = ref(null)

const filters = reactive({ execution_no: '', case_name: '', executor: '', result: '', dateRange: null })
const importConfig = reactive({ template: 'pytest', executor: '', project: '', time: null })
const createForm = reactive({
  case_id: null, result: '通过', actual_status_code: 200, response_time: 100, actual_response: ''
})

async function fetchExecutions() {
  try {
    const res = await executionApi.list({
      page: currentPage.value, page_size: pageSize.value,
      execution_no: filters.execution_no || undefined,
      case_name: filters.case_name || undefined,
      result: filters.result || undefined
    })
    executions.value = res.items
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
  Object.assign(filters, { execution_no: '', case_name: '', executor: '', result: '', dateRange: null })
  fetchExecutions()
}

function handleSelectionChange(rows) {
  selectedIds.value = rows.map(r => r.id)
}

function goToDetail(row) {
  router.push(`/executions/${row.id}`)
}

function handleFileChange(file) {
  importFile.value = file.raw
}

async function handleImport() {
  if (!importFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  const formData = new FormData()
  formData.append('file', importFile.value)
  try {
    const res = await executionApi.import(formData)
    ElMessage.success(`导入成功：共 ${res.total} 条，通过 ${res.passed}，失败 ${res.failed}`)
    showImportDrawer.value = false
    fetchExecutions()
  } catch (e) {}
}

async function handleCreateExecution() {
  if (!createForm.case_id) {
    ElMessage.warning('请选择关联用例')
    return
  }
  try {
    await executionApi.create(createForm)
    ElMessage.success('执行记录创建成功')
    showCreateDialog.value = false
    createForm.case_id = null
    createForm.result = '通过'
    createForm.actual_status_code = 200
    createForm.response_time = 100
    createForm.actual_response = ''
    fetchExecutions()
  } catch (e) {}
}

async function batchDelete() {
  await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 条记录？`, '提示', { type: 'warning' })
  try {
    await executionApi.batchDelete(selectedIds.value.join(','))
    ElMessage.success('删除成功')
    fetchExecutions()
  } catch (e) {}
}

function exportExecutions() {
  const dataStr = JSON.stringify(executions.value, null, 2)
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'executions_export.json'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

onMounted(() => {
  fetchExecutions()
  fetchUsers()
  // Fetch test cases for create dialog
  testCaseApi.list({ page: 1, page_size: 100 }).then(res => {
    caseList.value = res.items || []
  }).catch(() => {})
})
</script>

<style lang="scss" scoped>
.top-actions { display: flex; gap: 12px; margin-bottom: 16px; }
.filter-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
  .filter-item {
    display: flex; flex-direction: column; gap: 6px;
    label { font-size: 13px; color: #606266; }
  }
  .filter-actions { grid-column: span 3; display: flex; justify-content: flex-end; gap: 8px; }
}
.table-header { font-size: 13px; color: #606266; margin-bottom: 12px; }
.pagination-bar { display: flex; justify-content: center; margin-top: 16px; }
.import-panel {
  h4 { margin: 16px 0 8px; font-size: 14px; color: #303133; }
  .upload-area { margin-bottom: 16px; }
  .upload-text { font-size: 14px; color: #606266; margin-top: 8px; }
  .upload-hint { font-size: 12px; color: #909399; }
  .config-item { margin-bottom: 12px;
    label { display: block; font-size: 13px; color: #606266; margin-bottom: 4px; }
  }
  .import-footer { display: flex; justify-content: flex-end; gap: 12px; margin-top: 24px; }
}
</style>

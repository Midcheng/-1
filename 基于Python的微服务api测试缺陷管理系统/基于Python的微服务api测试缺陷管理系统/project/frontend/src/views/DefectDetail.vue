<template>
  <div class="defect-detail">
    <!-- Top Actions -->
    <div class="detail-header">
      <el-button @click="$router.back()" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <div class="header-actions">
        <el-button @click="openEditDialog">编辑缺陷</el-button>
        <el-button type="primary" @click="showStatusDialog = true">状态流转</el-button>
        <el-dropdown trigger="click" @command="handleMoreAction">
          <el-button>更多操作</el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="delete">删除缺陷</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" style="text-align: center; padding: 60px 0;">
      <el-icon class="is-loading" :size="32"><Loading /></el-icon>
      <p style="margin-top: 12px; color: #909399;">加载中...</p>
    </div>

    <template v-else-if="detail.id">
      <!-- Title -->
      <div class="defect-title-row">
        <h2>{{ detail.title }}</h2>
        <span :class="['severity-tag', getSeverityClass(detail.severity)]">{{ detail.severity }}</span>
      </div>

      <!-- Main Content -->
      <div class="detail-body">
        <!-- Left: Basic Info -->
        <div class="card detail-left">
          <div class="card-title">基本信息</div>
          <div class="info-grid">
            <div class="info-row"><span class="label">缺陷编号</span><span class="value">{{ detail.defect_no }}</span></div>
            <div class="info-row"><span class="label">缺陷状态</span><span class="value"><el-tag :type="getStatusType(detail.status)" size="small">{{ detail.status }}</el-tag></span></div>
            <div class="info-row"><span class="label">严重程度</span><span class="value"><span :class="['severity-tag', getSeverityClass(detail.severity)]">{{ detail.severity }}</span></span></div>
            <div class="info-row"><span class="label">优先级</span><span class="value"><span :class="['severity-tag', getPriorityClass(detail.priority)]">{{ detail.priority }}</span></span></div>
            <div class="info-row"><span class="label">项目名称</span><span class="value">{{ detail.project_name }}</span></div>
            <div class="info-row"><span class="label">所属模块</span><span class="value">{{ detail.module_name }}</span></div>
            <div class="info-row"><span class="label">提交人</span><span class="value">{{ detail.submitter }}</span></div>
            <div class="info-row"><span class="label">指派给</span><span class="value">{{ detail.assignee }}</span></div>
            <div class="info-row"><span class="label">创建时间</span><span class="value">{{ detail.created_at }}</span></div>
            <div class="info-row"><span class="label">更新时间</span><span class="value">{{ detail.updated_at }}</span></div>
            <div class="info-row" v-if="detail.related_case_no"><span class="label">关联用例</span><span class="value"><el-link type="primary">{{ detail.related_case_no }} {{ detail.related_case_name }}</el-link></span></div>
            <div class="info-row" v-if="detail.related_api"><span class="label">相关接口</span><span class="value">{{ detail.related_api }}</span></div>
            <div class="info-row" v-if="detail.fix_version"><span class="label">当前迭代</span><span class="value">{{ detail.fix_version }}</span></div>
            <div class="info-row" v-if="detail.tags"><span class="label">标签</span><span class="value">
              <el-tag size="small" style="margin-right: 4px" v-for="tag in detail.tags.split(',')" :key="tag">{{ tag }}</el-tag>
            </span></div>
          </div>

          <div class="card-title" style="margin-top: 20px">缺陷描述</div>
          <div class="description-content">
            <p>{{ detail.description || '暂无描述' }}</p>
          </div>
        </div>

        <!-- Right: Comments & Timeline -->
        <div class="detail-right">
          <el-tabs v-model="activeTab">
            <el-tab-pane label="评论/动态" name="comments">
              <div class="timeline-list">
                <div v-if="!detail.comments || detail.comments.length === 0" style="text-align: center; padding: 20px; color: #909399;">
                  暂无评论
                </div>
                <div class="timeline-item" v-for="comment in detail.comments" :key="comment.id">
                  <div class="timeline-header">
                    <div class="timeline-avatar"><el-icon><User /></el-icon></div>
                    <span class="timeline-user">{{ comment.user }}</span>
                    <span class="timeline-time">{{ comment.created_at }}</span>
                    <span class="timeline-action" v-if="comment.comment_type === 'status_change'">状态流转</span>
                  </div>
                  <div class="timeline-content">{{ comment.content }}</div>
                </div>
              </div>

              <!-- Comment Input -->
              <div class="comment-input">
                <el-input v-model="newComment" type="textarea" rows="2" placeholder="请输入评论内容..." :maxlength="1000" show-word-limit />
                <div class="comment-actions">
                  <div class="comment-tools">
                    <el-upload
                      action="#"
                      :auto-upload="false"
                      :show-file-list="false"
                      :on-change="handleAttachmentSelect"
                    >
                      <el-icon style="cursor: pointer"><Paperclip /></el-icon>
                    </el-upload>
                  </div>
                  <el-button type="primary" size="small" @click="submitComment">发送</el-button>
                </div>
              </div>
            </el-tab-pane>
            <el-tab-pane :label="`附件 (${(detail.attachments || []).length})`" name="attachments">
              <div class="attachment-list">
                <div v-if="!detail.attachments || detail.attachments.length === 0" style="text-align: center; padding: 20px; color: #909399;">
                  暂无附件
                </div>
                <div class="attachment-item" v-for="a in detail.attachments || []" :key="a.id">
                  <el-icon><Document /></el-icon>
                  <span>{{ a.filename }}</span>
                  <span class="file-size">{{ (a.file_size / 1024).toFixed(1) }} KB</span>
                </div>
                <el-upload
                  action="#"
                  :auto-upload="false"
                  :on-change="handleUploadAttachment"
                  :show-file-list="false"
                >
                  <el-button size="small" type="primary">上传附件</el-button>
                </el-upload>
              </div>
            </el-tab-pane>
            <el-tab-pane :label="`关联用例 (${detail.related_case_no ? 1 : 0})`" name="cases">
              <div class="related-case">
                <template v-if="detail.related_case_no">
                  <el-link type="primary">{{ detail.related_case_no }} - {{ detail.related_case_name }}</el-link>
                </template>
                <template v-else>
                  <span style="color: #909399;">暂无关联用例</span>
                </template>
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </div>
    </template>

    <!-- Empty State -->
    <div v-else style="text-align: center; padding: 60px 0; color: #909399;">
      未找到缺陷信息
    </div>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑缺陷" width="600px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="缺陷标题"><el-input v-model="editForm.title" /></el-form-item>
        <el-form-item label="严重程度">
          <el-select v-model="editForm.severity" style="width: 100%">
            <el-option label="严重" value="严重" /><el-option label="高" value="高" />
            <el-option label="中" value="中" /><el-option label="低" value="低" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="editForm.priority" style="width: 100%">
            <el-option label="高" value="高" /><el-option label="中" value="中" /><el-option label="低" value="低" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="editForm.description" type="textarea" rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- Status Transition Dialog -->
    <el-dialog v-model="showStatusDialog" title="缺陷状态流转" width="700px">
      <!-- Status Flow Visualization -->
      <div class="status-flow">
        <div class="flow-step" v-for="(step, idx) in statusSteps" :key="idx"
          :class="{ active: step.active, completed: step.completed }">
          <div class="step-icon"><el-icon><component :is="step.icon" /></el-icon></div>
          <div class="step-label">{{ step.label }}</div>
          <div class="step-time">{{ step.time }}</div>
        </div>
      </div>

      <div class="status-form-row">
        <div class="status-form">
          <h4>缺陷处理</h4>
          <el-form label-width="80px">
            <el-form-item label="指派给">
              <el-select v-model="statusForm.assignee_id" style="width: 100%">
                <el-option v-for="u in userList" :key="u.id" :label="u.username" :value="u.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="处理说明">
              <el-input v-model="statusForm.comment" type="textarea" rows="3" maxlength="500" show-word-limit />
            </el-form-item>
            <el-form-item label="修复版本">
              <el-select v-model="statusForm.fix_version" style="width: 100%">
                <el-option label="v1.2.1" value="v1.2.1" />
                <el-option label="v1.3.0" value="v1.3.0" />
              </el-select>
            </el-form-item>
            <el-form-item label="验证结果">
              <el-radio-group v-model="statusForm.verify_result">
                <el-radio label="通过">通过</el-radio>
                <el-radio label="不通过">不通过</el-radio>
                <el-radio label="待验证">待验证</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-form>
          <div class="form-actions">
            <el-button type="primary" @click="handleStatusChange('处理中')">提交处理</el-button>
            <el-button @click="handleStatusChange('待验证')">转待验证</el-button>
            <el-button type="success" @click="handleStatusChange('已关闭')">关闭缺陷</el-button>
            <el-button type="warning" plain @click="handleStatusChange('重新打开')">重新打开</el-button>
            <el-button @click="showStatusDialog = false">取消</el-button>
          </div>
        </div>

        <div class="status-history">
          <h4>处理历史</h4>
          <div class="history-list">
            <div v-if="!detail.comments || detail.comments.length === 0" style="text-align: center; padding: 20px; color: #909399;">
              暂无处理历史
            </div>
            <div class="history-item" v-for="comment in (detail.comments || []).filter(c => c.comment_type === 'status_change')" :key="comment.id">
              <div class="history-dot" style="background: #409eff"></div>
              <div class="history-info">
                <div class="history-title">{{ comment.user }} <span>{{ comment.created_at }}</span></div>
                <div class="history-desc">{{ comment.content }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { defectApi, authApi } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowLeft, User, Paperclip, Picture, Position, Document,
  Folder, Edit, Clock, CircleCheck, Check, Loading
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const detail = ref({})
const loading = ref(true)
const activeTab = ref('comments')
const newComment = ref('')
const showStatusDialog = ref(false)
const showEditDialog = ref(false)
const userList = ref([])

const statusForm = reactive({
  assignee_id: null, comment: '', fix_version: '', verify_result: '待验证'
})

const editForm = reactive({
  title: '', severity: '', priority: '', description: ''
})

const statusSteps = ref([
  { label: '新建', time: '', icon: 'Folder', completed: false, active: false },
  { label: '已分配', time: '', icon: 'Edit', completed: false, active: false },
  { label: '处理中', time: '', icon: 'Clock', completed: false, active: false },
  { label: '待验证', time: '', icon: 'Document', completed: false, active: false },
  { label: '已关闭', time: '', icon: 'CircleCheck', completed: false, active: false }
])

function getSeverityClass(s) { return { '严重': 'critical', '高': 'high', '中': 'medium', '低': 'low' }[s] || '' }
function getPriorityClass(p) { return { '高': 'high', '中': 'medium', '低': 'low' }[p] || '' }
function getStatusType(s) { return { '新建': 'success', '处理中': 'warning', '待验证': '', '已关闭': 'info' }[s] || '' }

function updateStatusSteps() {
  const statusOrder = ['新建', '已分配', '处理中', '待验证', '已关闭']
  const currentIdx = statusOrder.indexOf(detail.value.status)
  statusSteps.value = statusSteps.value.map((step, idx) => ({
    ...step,
    completed: idx < currentIdx,
    active: idx === currentIdx,
    time: idx <= currentIdx ? (detail.value.created_at || '') : '未开始'
  }))
}

function openEditDialog() {
  editForm.title = detail.value.title || ''
  editForm.severity = detail.value.severity || '高'
  editForm.priority = detail.value.priority || '高'
  editForm.description = detail.value.description || ''
  showEditDialog.value = true
}

async function handleEdit() {
  try {
    await defectApi.update(route.params.id, {
      title: editForm.title,
      severity: editForm.severity,
      priority: editForm.priority,
      description: editForm.description
    })
    ElMessage.success('缺陷更新成功')
    showEditDialog.value = false
    fetchDetail()
  } catch (e) {}
}

async function handleMoreAction(command) {
  if (command === 'delete') {
    await ElMessageBox.confirm('确定删除该缺陷？此操作不可恢复。', '提示', { type: 'warning' })
    try {
      await defectApi.delete(route.params.id)
      ElMessage.success('缺陷已删除')
      router.push('/defects')
    } catch (e) {}
  }
}

async function submitComment() {
  if (!newComment.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  try {
    await defectApi.addComment(route.params.id, { content: newComment.value })
    ElMessage.success('评论添加成功')
    newComment.value = ''
    fetchDetail()
  } catch (e) {}
}

async function handleStatusChange(newStatus) {
  try {
    await defectApi.updateStatus(route.params.id, {
      new_status: newStatus,
      assignee_id: statusForm.assignee_id,
      comment: statusForm.comment,
      fix_version: statusForm.fix_version
    })
    ElMessage.success('状态更新成功')
    showStatusDialog.value = false
    statusForm.comment = ''
    statusForm.fix_version = ''
    fetchDetail()
  } catch (e) {}
}

async function handleUploadAttachment(file) {
  const formData = new FormData()
  formData.append('file', file.raw)
  try {
    await defectApi.uploadAttachment(route.params.id, formData)
    ElMessage.success('附件上传成功')
    fetchDetail()
  } catch (e) {}
}

async function handleAttachmentSelect(file) {
  const formData = new FormData()
  formData.append('file', file.raw)
  try {
    await defectApi.uploadAttachment(route.params.id, formData)
    ElMessage.success('附件上传成功')
    fetchDetail()
  } catch (e) {}
}

async function fetchDetail() {
  loading.value = true
  try {
    detail.value = await defectApi.get(route.params.id)
    updateStatusSteps()
  } catch (e) {
    detail.value = {}
  } finally {
    loading.value = false
  }
}

async function fetchUsers() {
  try {
    const res = await authApi.getUsers()
    userList.value = Array.isArray(res) ? res : (res.items || [])
  } catch (e) {}
}

onMounted(() => {
  if (route.params.id) {
    fetchDetail()
    fetchUsers()
  } else {
    loading.value = false
  }
})
</script>

<style lang="scss" scoped>
.detail-header {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;
  .header-actions { display: flex; gap: 8px; }
}
.defect-title-row {
  display: flex; align-items: center; gap: 12px; margin-bottom: 20px;
  h2 { font-size: 20px; font-weight: 600; }
}
.detail-body { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.detail-left {
  .info-grid {
    .info-row {
      display: flex; padding: 8px 0; border-bottom: 1px solid #f0f0f0;
      .label { width: 80px; color: #909399; font-size: 13px; flex-shrink: 0; }
      .value { color: #303133; font-size: 13px; }
    }
  }
  .description-content { font-size: 13px; color: #606266; line-height: 1.8;
    ol { padding-left: 20px; }
  }
}
.detail-right {
  background: #fff; border-radius: 8px; padding: 20px;
  .timeline-list {
    max-height: 400px; overflow-y: auto;
    .timeline-item {
      padding: 12px 0; border-bottom: 1px solid #f5f5f5;
      .timeline-header {
        display: flex; align-items: center; gap: 8px; margin-bottom: 8px;
        .timeline-avatar { width: 28px; height: 28px; border-radius: 50%; background: #409eff; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 14px; }
        .timeline-user { font-weight: 500; font-size: 13px; }
        .timeline-time { font-size: 12px; color: #909399; }
        .timeline-action { margin-left: auto; font-size: 12px; color: #409eff; }
      }
      .timeline-content { font-size: 13px; color: #606266; padding-left: 36px; }
    }
  }
  .comment-input {
    margin-top: 16px;
    .comment-actions { display: flex; justify-content: space-between; align-items: center; margin-top: 8px;
      .comment-tools { display: flex; gap: 12px; color: #909399; cursor: pointer; }
    }
  }
}
.attachment-list {
  .attachment-item {
    display: flex; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid #f5f5f5;
    .file-size { color: #909399; font-size: 12px; margin-left: auto; }
  }
}
.status-flow {
  display: flex; justify-content: space-between; padding: 20px 0; margin-bottom: 20px;
  .flow-step {
    text-align: center; flex: 1; position: relative;
    .step-icon { width: 48px; height: 48px; border-radius: 50%; background: #f0f0f0; display: flex; align-items: center; justify-content: center; margin: 0 auto 8px; font-size: 20px; color: #909399; }
    .step-label { font-size: 13px; color: #606266; }
    .step-time { font-size: 11px; color: #909399; margin-top: 4px; }
    &.completed .step-icon { background: #e8f5e9; color: #67c23a; }
    &.active .step-icon { background: #fff3e0; color: #e6a23c; border: 2px solid #e6a23c; }
  }
}
.status-form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px;
  h4 { margin-bottom: 12px; font-size: 15px; }
  .form-actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 16px; }
}
.history-list {
  .history-item {
    display: flex; gap: 12px; padding: 12px 0; border-bottom: 1px solid #f5f5f5;
    .history-dot { width: 10px; height: 10px; border-radius: 50%; margin-top: 4px; flex-shrink: 0; }
    .history-info {
      .history-title { font-size: 13px; color: #303133; span { color: #909399; margin-left: 8px; font-size: 12px; } }
      .history-desc { font-size: 12px; color: #606266; margin-top: 4px; }
    }
  }
}
</style>

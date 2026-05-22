<template>
  <div class="execution-detail">
    <!-- Back button -->
    <div class="detail-header">
      <el-button @click="$router.back()" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" style="text-align: center; padding: 60px 0;">
      <el-icon class="is-loading" :size="32"><Loading /></el-icon>
      <p style="margin-top: 12px; color: #909399;">加载中...</p>
    </div>

    <template v-else-if="detail.id">
      <!-- Summary Cards -->
      <div class="summary-cards">
        <div class="summary-item">
          <div class="summary-label">执行结果</div>
          <div class="summary-value" :class="detail.result === '失败' ? 'fail' : 'pass'">
            {{ detail.result }}
          </div>
          <div class="summary-sub">状态码：{{ detail.actual_status_code || '-' }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">响应耗时</div>
          <div class="summary-value warning">{{ detail.response_time || '-' }} ms</div>
          <div class="summary-sub">{{ detail.response_time > 300 ? '超过阈值范围' : '正常范围' }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">关联用例</div>
          <div class="summary-value link">{{ detail.case_no || '-' }}</div>
          <div class="summary-sub">{{ detail.case_name || '-' }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">执行人</div>
          <div class="summary-value">{{ detail.executor || '-' }}</div>
          <div class="summary-sub">{{ detail.executed_at || '-' }}</div>
        </div>
      </div>

      <!-- Request & Response -->
      <div class="detail-row">
        <div class="card">
          <div class="card-title">请求信息</div>
          <div class="info-list">
            <div class="info-item">
              <span class="info-label">请求方法：</span>
              <span>{{ detail.request_method || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">接口地址：</span>
              <span>{{ detail.request_url || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">请求头：</span>
              <span>{{ detail.request_headers || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">请求体：</span>
              <span>{{ detail.request_body || '-' }}</span>
            </div>
          </div>

          <div class="card-title" style="margin-top: 20px">断言检查</div>
          <el-table :data="assertions" size="small" style="width: 100%">
            <el-table-column prop="item" label="检查项" width="100" />
            <el-table-column prop="expected" label="预期" width="80" />
            <el-table-column prop="actual" label="实际" width="80" />
            <el-table-column label="结果" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="row.expected === row.actual ? 'success' : 'danger'" size="small">
                  {{ row.expected === row.actual ? '通过' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <div class="card">
          <div class="card-title">响应内容</div>
          <div class="response-block">
            <pre>{{ responseContent || '暂无响应内容' }}</pre>
          </div>
          <el-button v-if="detail.result === '失败'" type="danger" style="margin-top: 16px" @click="createDefectFromExecution">
            基于失败结果创建缺陷
          </el-button>
        </div>
      </div>
    </template>

    <!-- Empty State -->
    <div v-else style="text-align: center; padding: 60px 0; color: #909399;">
      未找到执行记录
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { executionApi } from '@/api'
import { ArrowLeft, Loading } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const detail = ref({})
const loading = ref(true)
const assertions = ref([])
const responseContent = ref('')

function createDefectFromExecution() {
  const query = {
    create: 'true',
    title: `执行失败: ${detail.value.case_name || ''}`,
    description: `执行编号: ${detail.value.execution_no || ''}\n接口: ${detail.value.request_method || ''} ${detail.value.request_url || ''}\n预期状态码: ${detail.value.expected_status_code || ''}\n实际状态码: ${detail.value.actual_status_code || ''}\n执行时间: ${detail.value.executed_at || ''}`,
    related_case_no: detail.value.case_no || ''
  }
  router.push({ path: '/defects', query })
}

onMounted(async () => {
  const id = route.params.id
  if (id) {
    try {
      detail.value = await executionApi.get(id)
      // Build assertions from actual data
      const assertionList = []
      if (detail.value.expected_status_code != null || detail.value.actual_status_code != null) {
        assertionList.push({
          item: '状态码',
          expected: String(detail.value.expected_status_code || '200'),
          actual: String(detail.value.actual_status_code || '-')
        })
      }
      if (detail.value.response_time != null) {
        assertionList.push({
          item: '响应时间',
          expected: '< 3000',
          actual: String(detail.value.response_time) + ' ms'
        })
      }
      assertions.value = assertionList.length ? assertionList : [
        { item: '状态码', expected: '200', actual: String(detail.value.actual_status_code || '-') }
      ]
      // Set response content from API data
      if (detail.value.actual_response) {
        try {
          responseContent.value = typeof detail.value.actual_response === 'string'
            ? detail.value.actual_response
            : JSON.stringify(detail.value.actual_response, null, 2)
        } catch (e) {
          responseContent.value = String(detail.value.actual_response)
        }
      } else {
        responseContent.value = JSON.stringify({
          execution_no: detail.value.execution_no,
          result: detail.value.result,
          status_code: detail.value.actual_status_code,
          response_time: detail.value.response_time
        }, null, 2)
      }
    } catch (e) {
      detail.value = {}
    }
  }
  loading.value = false
})
</script>

<style lang="scss" scoped>
.detail-header {
  margin-bottom: 16px;
}
.summary-cards {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px;
  .summary-item {
    background: #fff; border-radius: 8px; padding: 20px;
    .summary-label { font-size: 13px; color: #909399; }
    .summary-value {
      font-size: 28px; font-weight: 700; margin: 8px 0 4px;
      &.fail { color: #f56c6c; }
      &.pass { color: #67c23a; }
      &.warning { color: #e6a23c; }
      &.link { color: #409eff; }
    }
    .summary-sub { font-size: 12px; color: #909399; }
  }
}
.detail-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.info-list {
  .info-item {
    padding: 10px 16px; background: #f5f7fa; border-radius: 6px; margin-bottom: 8px; font-size: 13px;
    .info-label { color: #606266; font-weight: 500; }
  }
}
.response-block {
  background: #1a1f36; border-radius: 8px; padding: 16px; color: #e0e0e0;
  pre { font-size: 13px; white-space: pre-wrap; font-family: 'Courier New', monospace; }
}
</style>

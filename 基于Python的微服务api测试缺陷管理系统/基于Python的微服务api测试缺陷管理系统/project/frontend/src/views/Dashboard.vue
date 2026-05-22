<template>
  <div class="dashboard">
    <!-- Stats Cards -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon blue"><el-icon :size="24"><Folder /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">项目总数</div>
          <div class="stat-value">{{ stats.project_count }}</div>
          <div class="stat-change up">较上周 +2</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon orange"><el-icon :size="24"><MagicStick /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">待处理缺陷</div>
          <div class="stat-value">{{ stats.pending_defects }}</div>
          <div class="stat-change">较昨日 +8</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><el-icon :size="24"><VideoPlay /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">本周执行用例</div>
          <div class="stat-value">{{ formatCount(stats.execution_count) }}</div>
          <div class="stat-change up">较上周 +18.6%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon purple"><el-icon :size="24"><CircleCheck /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">缺陷关闭率</div>
          <div class="stat-value">{{ stats.close_rate }}%</div>
          <div class="stat-change up">较上月 +6.3%</div>
        </div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="charts-row">
      <div class="card chart-card">
        <div class="card-title">缺陷状态分布</div>
        <div class="pie-chart-container">
          <div ref="pieChartRef" class="chart-dom" style="width: 220px; height: 220px;"></div>
          <div class="pie-legend">
            <div class="legend-item" v-for="item in statusData" :key="item.status">
              <span class="legend-dot" :style="{ background: item.color }"></span>
              <span class="legend-label">{{ item.status }}</span>
              <span class="legend-value">{{ item.count }} ({{ item.percentage }}%)</span>
            </div>
          </div>
        </div>
      </div>
      <div class="card chart-card">
        <div class="card-title">近七日缺陷趋势</div>
        <div ref="lineChartRef" class="chart-dom"></div>
      </div>
    </div>

    <!-- Bottom Row -->
    <div class="bottom-row">
      <div class="card">
        <div class="card-title">模块缺陷分布（TOP 5）</div>
        <div ref="barChartRef" class="chart-dom" style="height: 220px;"></div>
      </div>
      <div class="card">
        <div class="card-title">最新缺陷</div>
        <el-table :data="latestDefects" size="small" style="width: 100%">
          <el-table-column prop="defect_no" label="ID" width="140" />
          <el-table-column prop="title" label="缺陷标题" min-width="120" show-overflow-tooltip />
          <el-table-column prop="module_name" label="所属模块" width="100" />
          <el-table-column prop="severity" label="严重程度" width="80">
            <template #default="{ row }">
              <span :class="['severity-tag', getSeverityClass(row.severity)]">{{ row.severity }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="80">
            <template #default="{ row }">
              <span :class="['status-tag', getStatusClass(row.status)]">{{ row.status }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="140" />
          <el-table-column label="操作" width="60">
            <template #default="{ row }">
              <el-link type="primary" @click="$router.push(`/defects/${row.id}`)">查看</el-link>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { statisticsApi, defectApi } from '@/api'
import * as echarts from 'echarts'
import { Folder, MagicStick, VideoPlay, CircleCheck } from '@element-plus/icons-vue'

const pieChartRef = ref(null)
const lineChartRef = ref(null)
const barChartRef = ref(null)

const stats = ref({ project_count: 0, pending_defects: 0, execution_count: 0, close_rate: 0 })
const statusData = ref([])
const latestDefects = ref([])

const statusColors = { '新建': '#67c23a', '处理中': '#e6a23c', '待验证': '#409eff', '已关闭': '#909399', '已分配': '#f56c6c', '重新打开': '#9b59b6' }

function formatCount(count) {
  if (!count) return '0'
  if (count >= 1000) return (count / 1000).toFixed(1) + 'K'
  return String(count)
}

function getSeverityClass(severity) {
  return { '严重': 'critical', '高': 'high', '中': 'medium', '低': 'low' }[severity] || ''
}

function getStatusClass(status) {
  return { '新建': 'new', '处理中': 'processing', '待验证': 'pending', '已关闭': 'closed' }[status] || ''
}

function initPieChart() {
  if (!pieChartRef.value || !statusData.value.length) return
  const chart = echarts.init(pieChartRef.value)
  const total = statusData.value.reduce((sum, item) => sum + item.count, 0)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    graphic: {
      type: 'text',
      left: 'center',
      top: 'middle',
      style: { text: `共${total}条`, fontSize: 14, fontWeight: 'bold', fill: '#303133', textAlign: 'center' }
    },
    series: [{
      type: 'pie',
      radius: ['55%', '80%'],
      center: ['50%', '50%'],
      label: { show: false },
      data: statusData.value.map(item => ({
        name: item.status, value: item.count,
        itemStyle: { color: item.color }
      }))
    }]
  })
}

function initLineChart(trendData) {
  if (!lineChartRef.value || !trendData.length) return
  const chart = echarts.init(lineChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: {
      type: 'category',
      data: trendData.map(d => d.date),
      axisLine: { lineStyle: { color: '#dcdfe6' } },
      axisLabel: { color: '#606266' }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#ebeef5' } },
      axisLabel: { color: '#606266' }
    },
    series: [{
      type: 'line', data: trendData.map(d => d.count),
      smooth: true, symbol: 'circle', symbolSize: 8,
      lineStyle: { color: '#409eff', width: 2 },
      itemStyle: { color: '#409eff' },
      label: { show: true, position: 'top', color: '#303133' }
    }]
  })
}

function initBarChart(moduleData) {
  if (!barChartRef.value || !moduleData.length) return
  const chart = echarts.init(barChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 100, right: 30, top: 10, bottom: 30 },
    xAxis: { type: 'value', axisLabel: { color: '#606266' }, splitLine: { lineStyle: { color: '#ebeef5' } } },
    yAxis: { type: 'category', data: moduleData.map(d => d.module), axisLine: { show: false }, axisTick: { show: false }, axisLabel: { color: '#606266' } },
    series: [{
      type: 'bar', data: moduleData.map(d => d.count), barWidth: 16,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#409eff' }, { offset: 1, color: '#66b1ff' }
        ]),
        borderRadius: [0, 4, 4, 0]
      }
    }]
  })
}

onMounted(async () => {
  // Fetch dashboard stats
  try { stats.value = await statisticsApi.dashboard() } catch (e) {}

  // Fetch status distribution
  try {
    const distRes = await statisticsApi.statusDistribution({})
    statusData.value = (distRes.items || []).map(item => ({
      ...item, color: statusColors[item.status] || '#909399'
    }))
  } catch (e) {}

  // Fetch trend
  let trendData = []
  try { trendData = await statisticsApi.trend({ days: 7 }) } catch (e) {}

  // Fetch module distribution
  let moduleData = []
  try { moduleData = await statisticsApi.moduleDistribution({ limit: 5 }) } catch (e) {}

  // Fetch latest defects
  try {
    const res = await defectApi.list({ page: 1, page_size: 5 })
    latestDefects.value = res.items || []
  } catch (e) {}

  await nextTick()
  initPieChart()
  initLineChart(trendData)
  initBarChart(moduleData)
})
</script>

<style lang="scss" scoped>
.charts-row {
  display: grid;
  grid-template-columns: 1fr 1.2fr;
  gap: 16px;
  margin-bottom: 16px;
}

.chart-card {
  .pie-chart-container {
    display: flex;
    align-items: center;
    justify-content: center;

    .pie-legend {
      margin-left: 24px;

      .legend-item {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 12px;
        font-size: 13px;

        .legend-dot { width: 10px; height: 10px; border-radius: 50%; }
        .legend-label { color: #606266; }
        .legend-value { color: #303133; font-weight: 500; }
      }
    }
  }
}

.chart-dom { width: 100%; height: 260px; }

.bottom-row {
  display: grid;
  grid-template-columns: 1fr 1.5fr;
  gap: 16px;
}
</style>

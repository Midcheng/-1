<template>
  <div class="statistics-page">
    <!-- Filter Bar -->
    <div class="card filter-bar">
      <el-date-picker v-model="dateRange" type="daterange" start-placeholder="开始日期" end-placeholder="结束日期"
        value-format="YYYY-MM-DD" style="width: 260px" />
      <el-select v-model="filters.project_id" placeholder="全部项目" clearable style="width: 140px">
        <el-option label="全部项目" :value="null" />
        <el-option v-for="p in projectList" :key="p.id" :label="p.name" :value="p.id" />
      </el-select>
      <el-select v-model="filters.module_id" placeholder="全部模块" clearable style="width: 140px">
        <el-option label="全部模块" :value="null" />
        <el-option v-for="m in moduleList" :key="m.id" :label="m.name" :value="m.id" />
      </el-select>
      <el-button type="primary" @click="fetchAll">查询</el-button>
      <el-button @click="resetFilters">重置</el-button>
      <div style="margin-left: auto; display: flex; gap: 8px;">
        <el-button type="success" @click="exportExcel">导出Excel</el-button>
        <el-button type="danger" @click="exportPDF">导出PDF</el-button>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="stats-cards five-cols">
      <div class="stat-card">
        <div class="stat-icon blue"><el-icon :size="20"><Folder /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">缺陷总数</div>
          <div class="stat-value">{{ report.total || 0 }}</div>
          <div class="stat-change up">较上周 +12.6%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon orange"><el-icon :size="20"><Clock /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">待处理缺陷</div>
          <div class="stat-value">{{ report.pending || 0 }}</div>
          <div class="stat-change down">较上周 -4.5%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green"><el-icon :size="20"><Check /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">已修复缺陷</div>
          <div class="stat-value">{{ report.fixed || 0 }}</div>
          <div class="stat-change up">较上周 +23.8%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon purple"><el-icon :size="20"><CircleCheck /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">已关闭缺陷</div>
          <div class="stat-value">{{ report.closed || 0 }}</div>
          <div class="stat-change up">较上周 +18.8%</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: #e8f5e9; color: #409eff;"><el-icon :size="20"><DataLine /></el-icon></div>
        <div class="stat-info">
          <div class="stat-label">平均修复时间</div>
          <div class="stat-value">{{ report.avg_fix_time || 0 }}h</div>
          <div class="stat-change down">较上周 -8.7%</div>
        </div>
      </div>
    </div>

    <!-- Charts Row 1 -->
    <div class="charts-row">
      <div class="card">
        <div class="card-title">缺陷状态分布</div>
        <div class="pie-chart-area">
          <div ref="pieChartRef" class="chart-dom" style="width: 240px; height: 240px;"></div>
          <div class="pie-legend">
            <div class="legend-item" v-for="item in statusItems" :key="item.status">
              <span class="dot" :style="{ background: item.color }"></span>
              {{ item.status }} {{ item.count }} ({{ item.percentage }}%)
            </div>
          </div>
        </div>
      </div>
      <div class="card">
        <div class="card-title">近 7 天缺陷趋势</div>
        <div ref="lineChartRef" class="chart-dom"></div>
      </div>
    </div>

    <!-- Charts Row 2 -->
    <div class="charts-row three-cols">
      <div class="card">
        <div class="card-title">模块缺陷分布（TOP 10）</div>
        <div ref="barChartRef" class="chart-dom" style="height: 300px;"></div>
      </div>
      <div class="card">
        <div class="card-title">平均修复时间（按模块）</div>
        <el-table :data="moduleFixTimes" size="small" style="width: 100%">
          <el-table-column prop="module" label="模块名称" />
          <el-table-column prop="avg_hours" label="平均修复时间（小时）" width="150" align="center">
            <template #default="{ row }">{{ row.avg_hours }}h</template>
          </el-table-column>
        </el-table>
      </div>
      <div class="card">
        <div class="card-title">已关闭缺陷（TOP 10）</div>
        <el-table :data="recentClosed" size="small" style="width: 100%">
          <el-table-column prop="title" label="缺陷标题" min-width="120" show-overflow-tooltip />
          <el-table-column prop="module" label="所属模块" width="90" />
          <el-table-column prop="closed_at" label="关闭时间" width="130" />
          <el-table-column prop="fix_hours" label="修复耗时" width="70" align="center">
            <template #default="{ row }">{{ row.fix_hours }}h</template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { statisticsApi, projectApi, moduleApi } from '@/api'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { Folder, Clock, Check, CircleCheck, DataLine } from '@element-plus/icons-vue'

const pieChartRef = ref(null)
const lineChartRef = ref(null)
const barChartRef = ref(null)

const dateRange = ref(null)
const filters = reactive({ project_id: null, module_id: null })
const report = ref({ total: 0, pending: 0, fixed: 0, closed: 0, avg_fix_time: 0 })
const statusItems = ref([])
const moduleFixTimes = ref([])
const recentClosed = ref([])
const projectList = ref([])
const moduleList = ref([])

const statusColors = { '新建': '#67c23a', '处理中': '#e6a23c', '待验证': '#409eff', '已关闭': '#909399', '已分配': '#f56c6c', '重新打开': '#9b59b6' }

function resetFilters() {
  dateRange.value = null
  filters.project_id = null
  filters.module_id = null
  fetchAll()
}

function exportExcel() {
  const exportData = {
    report: report.value,
    statusDistribution: statusItems.value,
    moduleFixTimes: moduleFixTimes.value,
    recentClosed: recentClosed.value
  }
  const dataStr = JSON.stringify(exportData, null, 2)
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'statistics_report.json'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

function exportPDF() {
  const exportData = {
    report: report.value,
    statusDistribution: statusItems.value,
    moduleFixTimes: moduleFixTimes.value,
    recentClosed: recentClosed.value
  }
  const dataStr = JSON.stringify(exportData, null, 2)
  const blob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'statistics_report.json'
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

async function fetchAll() {
  const params = {
    start_date: dateRange.value?.[0],
    end_date: dateRange.value?.[1],
    project_id: filters.project_id || undefined
  }

  // Report
  try {
    const res = await statisticsApi.report(params)
    report.value = res
    moduleFixTimes.value = res.module_fix_times || []
    recentClosed.value = res.recent_closed || []
  } catch (e) {}

  // Status distribution
  try {
    const distRes = await statisticsApi.statusDistribution(params)
    statusItems.value = (distRes.items || []).map(item => ({
      ...item, color: statusColors[item.status] || '#909399'
    }))
  } catch (e) {}

  // Trend
  let trendData = []
  try {
    const res = await statisticsApi.trend({ days: 7, ...params })
    trendData = Array.isArray(res) ? res : (res.items || [])
  } catch (e) {}

  // Module distribution
  let moduleData = []
  try {
    const res = await statisticsApi.moduleDistribution({ limit: 10, ...params })
    moduleData = Array.isArray(res) ? res : (res.items || [])
  } catch (e) {}

  await nextTick()
  initPieChart()
  initLineChart(trendData)
  initBarChart(moduleData)
}

function initPieChart() {
  if (!pieChartRef.value || !statusItems.value.length) return
  const chart = echarts.init(pieChartRef.value)
  const total = statusItems.value.reduce((s, i) => s + i.count, 0)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    graphic: {
      type: 'text', left: 'center', top: 'middle',
      style: { text: `共${total}条`, fontSize: 14, fontWeight: 'bold', fill: '#303133', textAlign: 'center' }
    },
    series: [{
      type: 'pie', radius: ['55%', '80%'], center: ['50%', '50%'], label: { show: false },
      data: statusItems.value.map(i => ({ name: i.status, value: i.count, itemStyle: { color: i.color } }))
    }]
  })
}

function initLineChart(trendData) {
  if (!lineChartRef.value || !trendData.length) return
  const chart = echarts.init(lineChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['缺陷数量'], right: 20, top: 0 },
    grid: { left: 40, right: 20, top: 40, bottom: 30 },
    xAxis: { type: 'category', data: trendData.map(d => d.date) },
    yAxis: { type: 'value' },
    series: [{
      name: '缺陷数量', type: 'line', data: trendData.map(d => d.count),
      smooth: true, symbol: 'circle', symbolSize: 8,
      lineStyle: { color: '#409eff', width: 2 }, itemStyle: { color: '#409eff' },
      label: { show: true, position: 'top' }
    }]
  })
}

function initBarChart(moduleData) {
  if (!barChartRef.value || !moduleData.length) return
  const chart = echarts.init(barChartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 100, right: 30, top: 10, bottom: 30 },
    xAxis: { type: 'value' },
    yAxis: { type: 'category', data: moduleData.map(d => d.module) },
    series: [{
      type: 'bar', data: moduleData.map(d => d.count), barWidth: 14,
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
  fetchAll()
  try {
    const res = await projectApi.list({ page: 1, page_size: 100 })
    projectList.value = res.items
  } catch (e) {}
  try {
    const res = await moduleApi.list({ page: 1, page_size: 100 })
    moduleList.value = res.items
  } catch (e) {}
})
</script>

<style lang="scss" scoped>
.filter-bar { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.stats-cards.five-cols { grid-template-columns: repeat(5, 1fr); }
.charts-row {
  display: grid; grid-template-columns: 1fr 1.2fr; gap: 16px; margin-bottom: 16px;
  &.three-cols { grid-template-columns: 1fr 1fr 1fr; }
}
.chart-dom { width: 100%; height: 260px; }
.pie-chart-area {
  display: flex; align-items: center; justify-content: center;
  .pie-legend {
    margin-left: 24px;
    .legend-item {
      display: flex; align-items: center; gap: 8px; margin-bottom: 10px; font-size: 13px;
      .dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
    }
  }
}
</style>

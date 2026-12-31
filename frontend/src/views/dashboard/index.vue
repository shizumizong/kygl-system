<template>
  <div class="page dashboard" v-loading="loading">
    <!-- 顶部欢迎区 -->
    <section class="hero panel">
      <div class="hero-text">
        <div class="hero-eyebrow">{{ todayText }}</div>
        <h2>{{ greeting }}，{{ user?.nickName || user?.username }}</h2>
        <p>科研项目与论文成果数据实时汇总，以下指标均直接来自 MySQL 数据库。</p>
      </div>
      <div class="hero-actions">
        <el-button :icon="Refresh" :loading="loading" @click="loadData">刷新数据</el-button>
        <el-button type="primary" :icon="Folder" @click="router.push('/projects')">进入项目管理</el-button>
      </div>
      <div class="hero-art">
        <span class="ring ring-1"></span>
        <span class="ring ring-2"></span>
        <span class="ring ring-3"></span>
      </div>
    </section>

    <!-- 统计卡片 -->
    <section class="stat-grid">
      <div class="stat-card panel" v-for="card in statCards" :key="card.key">
        <div class="stat-icon" :style="{ background: card.bg, color: card.color }">
          <el-icon :size="22"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-label">{{ card.label }}</div>
          <div class="stat-value">{{ card.value }}<small>{{ card.unit }}</small></div>
          <div class="stat-sub">{{ card.sub }}</div>
        </div>
      </div>
    </section>

    <!-- 第一行图表：论文趋势 + 项目类别分布 -->
    <section class="chart-row row-2">
      <div class="panel panel-pad chart-card">
        <div class="panel-title">
          <span>近 5 年论文发表趋势</span>
          <small>{{ trendRange }}</small>
        </div>
        <div ref="trendRef" class="chart chart-md"></div>
      </div>
      <div class="panel panel-pad chart-card">
        <div class="panel-title">
          <span>项目类别分布</span>
          <small>共 {{ overview?.cards.projectTotal || 0 }} 个项目</small>
        </div>
        <div ref="catRef" class="chart chart-md"></div>
      </div>
    </section>

    <!-- 第二行：负责人排行 + 近期动态 -->
    <section class="chart-row row-2">
      <div class="panel panel-pad chart-card">
        <div class="panel-title">
          <span>负责人项目数量排行</span>
          <small>按部门 / 负责人统计</small>
        </div>
        <div ref="leaderRef" class="chart chart-md"></div>
      </div>

      <div class="panel panel-pad logs-card">
        <div class="panel-title">
          <span>近期动态</span>
          <el-button link type="primary" @click="router.push('/logs')" v-if="canViewLogs">
            查看全部<el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </div>
        <div class="log-list" v-if="overview?.recentLogs?.length">
          <div class="log-item" v-for="log in overview.recentLogs" :key="log.operId">
            <span class="log-icon" :class="'type-' + log.businessType">
              <el-icon :size="15"><component :is="logIcon(log.businessType)" /></el-icon>
            </span>
            <div class="log-main">
              <div class="log-line">
                <b>{{ log.operName }}</b>
                <span class="log-action">{{ log.businessLabel }}</span>
                <span class="log-module">{{ log.title }}</span>
              </div>
              <div class="log-desc">{{ log.operParam || log.operUrl }}</div>
            </div>
            <span class="log-time">{{ shortTime(log.createTime) }}</span>
          </div>
        </div>
        <el-empty v-else description="暂无操作记录" :image-size="70" />
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import * as echarts from 'echarts';
import { Folder, Refresh, ArrowRight } from '@element-plus/icons-vue';
import { getOverview } from '/@/api/dashboard';
import { getUser, hasPerm } from '/@/utils/auth';

const router = useRouter();
const user = ref(getUser());
const loading = ref(false);
const canViewLogs = computed(() => hasPerm('log:list'));

const overview = ref<any>(null);
const trendRef = ref<HTMLDivElement>();
const catRef = ref<HTMLDivElement>();
const leaderRef = ref<HTMLDivElement>();
let charts: echarts.ECharts[] = [];

const statCards = computed(() => {
  const c = overview.value?.cards || {};
  const total = c.projectTotal || 0;
  const ongoing = c.ongoingProjects || 0;
  const ratio = total > 0 ? Math.round((ongoing / total) * 100) : 0;
  return [
    {
      key: 'projectTotal',
      label: '项目总数',
      value: total,
      unit: ' 项',
      sub: '覆盖国家级、省部级、横向与校级',
      icon: 'Folder',
      color: '#3556e8',
      bg: '#eef2ff',
    },
    {
      key: 'paperTotal',
      label: '论文总数',
      value: c.paperTotal || 0,
      unit: ' 篇',
      sub: '含期刊与会议论文成果',
      icon: 'Document',
      color: '#12b76a',
      bg: '#e8f8f0',
    },
    {
      key: 'ongoingProjects',
      label: '进行中项目',
      value: ongoing,
      unit: ' 项',
      sub: `占全部项目的 ${ratio}%`,
      icon: 'Timer',
      color: '#f79009',
      bg: '#fff4e5',
    },
    {
      key: 'thisYearPapers',
      label: '今年论文数',
      value: c.thisYearPapers || 0,
      unit: ' 篇',
      sub: `${c.currentYear || new Date().getFullYear()} 年发表`,
      icon: 'TrendCharts',
      color: '#0ea5e9',
      bg: '#e6f6fe',
    },
  ];
});

const trendRange = computed(() => {
  const list = overview.value?.paperTrend || [];
  if (!list.length) return '';
  return `${list[0].year} — ${list[list.length - 1].year}`;
});

const todayText = computed(() => {
  const d = new Date();
  const weeks = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
  return `${d.getFullYear()} 年 ${d.getMonth() + 1} 月 ${d.getDate()} 日 · ${weeks[d.getDay()]}`;
});

const greeting = computed(() => {
  const h = new Date().getHours();
  if (h < 6) return '夜深了';
  if (h < 12) return '上午好';
  if (h < 14) return '中午好';
  if (h < 18) return '下午好';
  return '晚上好';
});

function logIcon(type: number): string {
  switch (type) {
    case 1:
      return 'Plus';
    case 2:
      return 'EditPen';
    case 3:
      return 'Delete';
    case 4:
      return 'Key';
    case 5:
      return 'Upload';
    case 6:
      return 'SwitchButton';
    default:
      return 'InfoFilled';
  }
}

function shortTime(t: string): string {
  if (!t) return '';
  return t.length > 16 ? t.slice(5, 16) : t;
}

function disposeCharts() {
  charts.forEach((c) => c.dispose());
  charts = [];
}

function renderTrend() {
  if (!trendRef.value || !overview.value) return;
  const data = overview.value.paperTrend || [];
  const chart = echarts.init(trendRef.value);
  chart.setOption({
    grid: { left: 6, right: 18, top: 30, bottom: 4, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(16, 28, 58, 0.92)',
      borderWidth: 0,
      textStyle: { color: '#fff', fontSize: 12 },
      axisPointer: { type: 'line', lineStyle: { color: '#c7d2f8', type: 'dashed' } },
      formatter: (params: any) => `${params[0].axisValue} 年<br/>发表论文 <b>${params[0].value}</b> 篇`,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map((d: any) => d.year),
      axisLine: { lineStyle: { color: '#dfe5f2' } },
      axisTick: { show: false },
      axisLabel: { color: '#6b7896', fontSize: 12, formatter: '{value}' },
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      splitLine: { lineStyle: { color: '#eef1f8', type: 'dashed' } },
      axisLabel: { color: '#8692ad', fontSize: 12 },
    },
    series: [
      {
        name: '论文数',
        type: 'line',
        smooth: 0.4,
        symbol: 'circle',
        symbolSize: 9,
        data: data.map((d: any) => d.count),
        lineStyle: { width: 3, color: '#3556e8' },
        itemStyle: { color: '#3556e8', borderColor: '#fff', borderWidth: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(53, 86, 232, 0.28)' },
            { offset: 1, color: 'rgba(53, 86, 232, 0.02)' },
          ]),
        },
        label: { show: true, position: 'top', color: '#3556e8', fontWeight: 600, fontSize: 12 },
      },
    ],
  });
  charts.push(chart);
}

function renderCategory() {
  if (!catRef.value || !overview.value) return;
  const data = overview.value.categoryDistribution || [];
  const chart = echarts.init(catRef.value);
  const colors = ['#3556e8', '#f79009', '#0ea5e9', '#12b76a', '#8b5cf6'];
  chart.setOption({
    color: colors,
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(16, 28, 58, 0.92)',
      borderWidth: 0,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: '{b}：{c} 项（{d}%）',
    },
    legend: {
      bottom: 0,
      icon: 'circle',
      itemWidth: 9,
      itemHeight: 9,
      itemGap: 14,
      textStyle: { color: '#5b6785', fontSize: 12 },
    },
    title: {
      text: String(overview.value.cards.projectTotal || 0),
      subtext: '项目总数',
      left: 'center',
      top: '34%',
      textStyle: { fontSize: 26, fontWeight: 700, color: '#1f2a44' },
      subtextStyle: { fontSize: 12, color: '#8692ad' },
      itemGap: 2,
    },
    series: [
      {
        name: '项目类别',
        type: 'pie',
        radius: ['52%', '74%'],
        center: ['50%', '44%'],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: '#fff', borderWidth: 3, borderRadius: 6 },
        label: { show: false },
        emphasis: { scale: true, scaleSize: 5 },
        data: data.filter((d: any) => d.value > 0),
      },
    ],
  });
  charts.push(chart);
}

function renderLeader() {
  if (!leaderRef.value || !overview.value) return;
  const data = overview.value.leaderRanking || [];
  const chart = echarts.init(leaderRef.value);
  chart.setOption({
    grid: { left: 6, right: 16, top: 34, bottom: 4, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(16, 28, 58, 0.92)',
      borderWidth: 0,
      textStyle: { color: '#fff', fontSize: 12 },
      axisPointer: { type: 'shadow', shadowStyle: { color: 'rgba(53, 86, 232, 0.06)' } },
      formatter: (params: any) => {
        const item = data[params[0].dataIndex];
        return `${item.name}（${item.dept}）<br/>主持项目 <b>${item.count}</b> 项`;
      },
    },
    xAxis: {
      type: 'category',
      data: data.map((d: any) => d.name),
      axisLine: { lineStyle: { color: '#dfe5f2' } },
      axisTick: { show: false },
      axisLabel: {
        color: '#5b6785',
        fontSize: 12,
        interval: 0,
        formatter: (value: string, index: number) => `${value}\n${data[index]?.dept || ''}`,
        lineHeight: 17,
      },
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      splitLine: { lineStyle: { color: '#eef1f8', type: 'dashed' } },
      axisLabel: { color: '#8692ad', fontSize: 12 },
    },
    series: [
      {
        type: 'bar',
        barWidth: 26,
        data: data.map((d: any) => d.count),
        itemStyle: {
          borderRadius: [7, 7, 0, 0],
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#5b7cff' },
            { offset: 1, color: '#3556e8' },
          ]),
        },
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#7b96ff' },
              { offset: 1, color: '#2743c4' },
            ]),
          },
        },
        label: { show: true, position: 'top', color: '#2743c4', fontWeight: 700, fontSize: 12 },
      },
    ],
  });
  charts.push(chart);
}

function renderCharts() {
  disposeCharts();
  renderTrend();
  renderCategory();
  renderLeader();
}

function handleResize() {
  charts.forEach((c) => c.resize());
}

async function loadData() {
  loading.value = true;
  try {
    const res: any = await getOverview();
    overview.value = res.data;
    await nextTick();
    renderCharts();
  } catch (e) {
    // 错误已由拦截器提示
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  loadData();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  disposeCharts();
});
</script>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
  padding: 24px 28px;
  background:
    radial-gradient(340px 200px at 92% 20%, rgba(91, 124, 255, 0.16), transparent 70%),
    linear-gradient(120deg, #ffffff 0%, #f6f8ff 100%);
}

.hero-text {
  position: relative;
  z-index: 1;
}

.hero-eyebrow {
  font-size: 12px;
  color: var(--ink-3);
  letter-spacing: 0.4px;
}

.hero h2 {
  margin: 8px 0 6px;
  font-size: 23px;
  font-weight: 700;
  color: var(--ink);
}

.hero p {
  margin: 0;
  font-size: 13px;
  color: var(--ink-2);
}

.hero-actions {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 10px;
}

.hero-art .ring {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(53, 86, 232, 0.14);
}

.ring-1 { width: 170px; height: 170px; right: 230px; top: -70px; }
.ring-2 { width: 250px; height: 250px; right: 190px; top: -110px; }
.ring-3 { width: 92px; height: 92px; right: 120px; bottom: -34px; background: rgba(53, 86, 232, 0.05); }

/* 统计卡片 */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 20px;
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 26px rgba(24, 44, 88, 0.08);
}

.stat-icon {
  width: 46px;
  height: 46px;
  flex-shrink: 0;
  border-radius: 13px;
  display: grid;
  place-items: center;
}

.stat-label {
  font-size: 13px;
  color: var(--ink-2);
}

.stat-value {
  margin-top: 4px;
  font-size: 30px;
  line-height: 1.1;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.5px;
}

.stat-value small {
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-3);
  margin-left: 2px;
}

.stat-sub {
  margin-top: 6px;
  font-size: 11.5px;
  color: var(--ink-3);
}

/* 图表 */
.chart-row {
  display: grid;
  gap: 16px;
}

.row-2 {
  grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
}

.chart-card {
  min-width: 0;
}

.chart {
  width: 100%;
}

.chart-md {
  height: 288px;
}

/* 近期动态 */
.logs-card {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.log-list {
  display: flex;
  flex-direction: column;
  gap: 3px;
  max-height: 272px;
  overflow-y: auto;
  padding-right: 4px;
}

.log-item {
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 8px 4px;
  border-radius: 9px;
  transition: background 0.16s ease;
}

.log-item:hover {
  background: #f7f9fd;
}

.log-icon {
  width: 30px;
  height: 30px;
  flex-shrink: 0;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: #eef2ff;
  color: #3556e8;
}

.log-icon.type-1 { background: #e8f8f0; color: #12b76a; }
.log-icon.type-2 { background: #eef2ff; color: #3556e8; }
.log-icon.type-3 { background: #feeceb; color: #f04438; }
.log-icon.type-4 { background: #e6f6fe; color: #0ea5e9; }
.log-icon.type-5 { background: #fff4e5; color: #f79009; }

.log-main {
  flex: 1;
  min-width: 0;
}

.log-line {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  font-size: 12.5px;
  color: var(--ink);
}

.log-line b {
  font-weight: 600;
}

.log-action {
  padding: 1px 7px;
  border-radius: 5px;
  background: #f1f4fb;
  color: #5b6785;
  font-size: 11px;
}

.log-module {
  color: var(--ink-2);
  font-size: 12px;
}

.log-desc {
  margin-top: 2px;
  font-size: 11.5px;
  color: var(--ink-3);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.log-time {
  flex-shrink: 0;
  font-size: 11px;
  color: #9aa5bd;
  padding-top: 2px;
}

@media (max-width: 1200px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .row-2 {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }
}
</style>

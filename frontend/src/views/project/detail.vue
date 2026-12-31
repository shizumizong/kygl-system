<template>
  <div class="page detail-page" v-loading="loading">
    <div class="back-line">
      <el-button link :icon="ArrowLeft" @click="router.push('/projects')">返回科研项目列表</el-button>
    </div>

    <template v-if="project">
      <!-- 项目头部 -->
      <section class="panel head-card">
        <div class="head-main">
          <div class="head-tags">
            <span :class="categoryClass(project.category)">{{ project.category }}</span>
            <span :class="statusClass(project.status)">{{ project.status }}</span>
            <span class="id-chip">{{ project.projectId }}</span>
          </div>
          <h1>{{ project.projectName }}</h1>
          <div class="head-meta">
            <span><el-icon><User /></el-icon>{{ project.leaderName }}（{{ project.leader }}）</span>
            <span><el-icon><OfficeBuilding /></el-icon>{{ project.leaderDept || '—' }}</span>
            <span><el-icon><Calendar /></el-icon>{{ project.startDate }} 至 {{ project.endDate || '长期' }}</span>
          </div>
        </div>
        <div class="head-actions">
          <el-button v-if="canEdit" :icon="EditPen" @click="onEdit">编辑项目</el-button>
          <el-button v-if="canDelete" type="danger" plain :icon="Delete" @click="onDelete">删除项目</el-button>
        </div>
      </section>

      <div class="detail-grid">
        <!-- 左侧主内容 -->
        <div class="col-main">
          <section class="panel panel-pad">
            <div class="panel-title">
              <span>项目基本信息</span>
              <small>更新时间：{{ project.updateTime || project.createTime || '—' }}</small>
            </div>
            <div class="info-grid">
              <div class="info-item">
                <label>项目编号</label>
                <div class="mono">{{ project.projectId }}</div>
              </div>
              <div class="info-item">
                <label>项目类别</label>
                <div>{{ project.category }}</div>
              </div>
              <div class="info-item span-2">
                <label>项目名称</label>
                <div>{{ project.projectName }}</div>
              </div>
              <div class="info-item">
                <label>项目负责人</label>
                <div>{{ project.leaderName }} <small>（账号：{{ project.leader }}）</small></div>
              </div>
              <div class="info-item">
                <label>所属部门</label>
                <div>{{ project.leaderDept || '—' }}</div>
              </div>
              <div class="info-item">
                <label>开始日期</label>
                <div>{{ project.startDate }}</div>
              </div>
              <div class="info-item">
                <label>结束日期</label>
                <div>{{ project.endDate || '未设置' }}</div>
              </div>
              <div class="info-item">
                <label>经费预算</label>
                <div class="money">¥ {{ formatMoney(project.budget) }} 万元</div>
              </div>
              <div class="info-item">
                <label>项目状态</label>
                <div><span :class="statusClass(project.status)">{{ project.status }}</span></div>
              </div>
              <div class="info-item">
                <label>创建时间</label>
                <div>{{ project.createTime || '—' }}</div>
              </div>
              <div class="info-item">
                <label>项目附件</label>
                <div>
                  <a v-if="project.attachment" :href="`/api/v1/files/${project.attachment}`" target="_blank" rel="noopener">
                    <el-icon style="vertical-align: -2px"><Paperclip /></el-icon> 查看附件
                  </a>
                  <span v-else class="muted">暂未上传附件</span>
                </div>
              </div>
            </div>
          </section>

          <!-- 关联论文 -->
          <section class="panel panel-pad">
            <div class="panel-title">
              <span>关联论文 <em class="count-badge">{{ papers.length }}</em></span>
              <el-button v-if="canAddPaper" type="primary" size="small" :icon="Plus" @click="onAddPaper">新增论文</el-button>
            </div>
            <el-table :data="papers" row-key="paperId">
              <el-table-column label="论文标题" min-width="210" show-overflow-tooltip>
                <template #default="{ row }">
                  <span class="paper-title">{{ row.title }}</span>
                  <span v-if="row.isRepresentative" class="rep-badge">代表性</span>
                </template>
              </el-table-column>
              <el-table-column label="作者" prop="authors" min-width="100" show-overflow-tooltip />
              <el-table-column label="期刊/会议" prop="journal" min-width="128" show-overflow-tooltip>
                <template #default="{ row }">{{ row.journal || '—' }}</template>
              </el-table-column>
              <el-table-column label="年份" width="62" align="center">
                <template #default="{ row }">{{ row.publicationYear || '—' }}</template>
              </el-table-column>
              <el-table-column label="操作" width="106" align="center">
                <template #default="{ row }">
                  <div class="op-cell">
                    <el-button v-if="canEditPaper" link type="primary" @click="onEditPaper(row)">编辑</el-button>
                    <el-button v-if="canDeletePaper" link type="danger" @click="onDeletePaper(row)">删除</el-button>
                  </div>
                </template>
              </el-table-column>
              <template #empty>
                <el-empty description="该项目暂未关联论文" :image-size="70" />
              </template>
            </el-table>
          </section>
        </div>

        <!-- 右侧概览 -->
        <div class="col-side">
          <section class="panel panel-pad side-card">
            <div class="panel-title"><span>项目概览</span></div>
            <div class="budget-box">
              <span class="budget-label">经费预算</span>
              <div class="budget-num">{{ formatMoney(project.budget) }}<small>万元</small></div>
            </div>
            <div class="side-stats">
              <div class="side-stat">
                <b>{{ papers.length }}</b>
                <span>关联论文</span>
              </div>
              <div class="side-stat">
                <b>{{ repCount }}</b>
                <span>代表性成果</span>
              </div>
              <div class="side-stat">
                <b>{{ durationText }}</b>
                <span>项目周期</span>
              </div>
            </div>
          </section>

          <section class="panel panel-pad side-card">
            <div class="panel-title"><span>项目附件</span></div>
            <div v-if="project.attachment" class="att-box">
              <el-icon :size="20"><Document /></el-icon>
              <div class="att-info">
                <b>已上传附件</b>
                <a :href="`/api/v1/files/${project.attachment}`" target="_blank" rel="noopener">点击查看 / 下载</a>
              </div>
            </div>
            <div v-else class="att-empty">暂未上传附件（支持 PDF / Office / 压缩包 / 图片，最大 10MB）</div>
            <el-upload
              v-if="canUpload"
              :show-file-list="false"
              :http-request="doUpload"
              :before-upload="beforeUpload"
              accept=".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.zip,.rar,.png,.jpg,.jpeg"
            >
              <el-button type="primary" plain :loading="uploading" :icon="Upload" style="margin-top: 12px">
                {{ project.attachment ? '重新上传附件' : '上传项目附件' }}
              </el-button>
            </el-upload>
          </section>

          <section class="panel panel-pad side-card tip-card">
            <div class="tip-title"><el-icon><InfoFilled /></el-icon>说明</div>
            <p>删除项目不会删除已关联的论文，论文的所属项目字段会被置空；删除论文不影响项目信息。</p>
          </section>
        </div>
      </div>

      <ProjectForm ref="projectFormRef" @saved="loadProject" />
      <PaperForm ref="paperFormRef" @saved="loadProject" />
    </template>

    <el-empty v-else-if="!loading" description="未找到该科研项目">
      <el-button type="primary" @click="router.push('/projects')">返回项目列表</el-button>
    </el-empty>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import {
  ArrowLeft, User, OfficeBuilding, Calendar, EditPen, Delete, Plus, Paperclip,
  Document, Upload, InfoFilled,
} from '@element-plus/icons-vue';
import { deleteProject, getProject, uploadAttachment } from '/@/api/project';
import { deletePaper } from '/@/api/paper';
import { hasPerm } from '/@/utils/auth';
import { categoryClass, formatMoney, statusClass } from '/@/utils/format';
import ProjectForm from './component/ProjectForm.vue';
import PaperForm from '/@/views/paper/component/PaperForm.vue';

const route = useRoute();
const router = useRouter();
const loading = ref(false);
const uploading = ref(false);
const project = ref<any>(null);
const projectFormRef = ref();
const paperFormRef = ref();

const canEdit = computed(() => hasPerm('project:edit'));
const canDelete = computed(() => hasPerm('project:delete'));
const canUpload = computed(() => hasPerm('project:upload'));
const canAddPaper = computed(() => hasPerm('paper:add'));
const canEditPaper = computed(() => hasPerm('paper:edit'));
const canDeletePaper = computed(() => hasPerm('paper:delete'));

const papers = computed(() => project.value?.papers || []);
const repCount = computed(() => papers.value.filter((p: any) => p.isRepresentative).length);

const durationText = computed(() => {
  if (!project.value?.startDate) return '—';
  const start = new Date(project.value.startDate).getTime();
  const end = project.value.endDate ? new Date(project.value.endDate).getTime() : Date.now();
  const months = Math.max(1, Math.round((end - start) / (30 * 24 * 3600 * 1000)));
  return months >= 12 ? `${(months / 12).toFixed(1)} 年` : `${months} 个月`;
});

async function loadProject() {
  const id = route.params.id as string;
  loading.value = true;
  try {
    const res: any = await getProject(id);
    project.value = res.data;
  } catch (e) {
    project.value = null;
  } finally {
    loading.value = false;
  }
}

function onEdit() {
  projectFormRef.value?.open(project.value);
}

async function onDelete() {
  const p = project.value;
  try {
    await ElMessageBox.confirm(
      `确定删除项目「${p.projectName}」（${p.projectId}）吗？`,
      '删除确认',
      { type: 'warning', confirmButtonText: '确定删除', cancelButtonText: '取消' }
    );
  } catch (e) {
    return;
  }
  try {
    await deleteProject(p.projectId);
    ElMessage.success('项目已删除');
    router.push('/projects');
  } catch (e) {
    // 拦截器已提示
  }
}

function onAddPaper() {
  paperFormRef.value?.open(undefined, project.value.projectId);
}

function onEditPaper(row: any) {
  paperFormRef.value?.open(row);
}

async function onDeletePaper(row: any) {
  try {
    await ElMessageBox.confirm(`确定删除论文《${row.title}》吗？`, '删除确认', {
      type: 'warning',
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
    });
  } catch (e) {
    return;
  }
  try {
    await deletePaper(row.paperId);
    ElMessage.success('论文已删除');
    loadProject();
  } catch (e) {
    // 拦截器已提示
  }
}

function beforeUpload(file: File) {
  if (file.size > 10 * 1024 * 1024) {
    ElMessage.error('附件大小不能超过 10MB');
    return false;
  }
  return true;
}

async function doUpload(options: any) {
  uploading.value = true;
  try {
    const res: any = await uploadAttachment(project.value.projectId, options.file);
    project.value.attachment = res.data.attachment;
    ElMessage.success('附件上传成功');
  } catch (e) {
    // 拦截器已提示
  } finally {
    uploading.value = false;
  }
}

watch(
  () => route.params.id,
  () => {
    if (route.params.id) loadProject();
  }
);

onMounted(loadProject);
</script>

<style scoped>
.back-line {
  margin-bottom: -6px;
}

.head-card {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  flex-wrap: wrap;
  padding: 24px 26px;
  background:
    radial-gradient(300px 160px at 95% 0%, rgba(91, 124, 255, 0.14), transparent 70%),
    linear-gradient(120deg, #ffffff 0%, #f7f9ff 100%);
}

.head-tags {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.id-chip {
  padding: 3px 9px;
  border-radius: 7px;
  background: #f1f4fb;
  color: #5b6785;
  font-size: 12px;
  font-family: 'Consolas', monospace;
  font-weight: 600;
}

.head-card h1 {
  margin: 12px 0 10px;
  font-size: 24px;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.35;
}

.head-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 13px;
  color: var(--ink-2);
}

.head-meta span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.head-actions {
  display: flex;
  align-items: flex-start;
  gap: 8px;
}

.detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 16px;
  align-items: start;
}

.col-main {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}

.col-side {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 4px 28px;
}

.info-item {
  padding: 11px 0;
  border-bottom: 1px dashed #edf0f7;
}

.info-item.span-2 {
  grid-column: span 2;
}

.info-item label {
  display: block;
  font-size: 12px;
  color: var(--ink-3);
  margin-bottom: 5px;
}

.info-item div {
  font-size: 13.5px;
  color: var(--ink);
  line-height: 1.5;
  word-break: break-word;
}

.info-item div small {
  color: var(--ink-3);
  font-size: 12px;
}

.mono {
  font-family: 'Consolas', monospace;
  font-weight: 600;
}

.money {
  font-weight: 700;
  color: var(--primary);
}

.muted {
  color: #a7b0c5;
}

.op-cell {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
}

.op-cell .el-button + .el-button {
  margin-left: 6px;
}

.count-badge {
  display: inline-grid;
  place-items: center;
  min-width: 22px;
  height: 20px;
  padding: 0 6px;
  margin-left: 4px;
  border-radius: 6px;
  background: var(--primary-soft);
  color: var(--primary);
  font-style: normal;
  font-size: 12px;
  font-weight: 700;
}

.paper-title {
  font-weight: 500;
  color: var(--ink);
}

.rep-badge {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 6px;
  border-radius: 5px;
  background: #fff4e5;
  color: #b54708;
  font-size: 11px;
  font-weight: 600;
}

.side-card {
  padding: 18px;
}

.budget-box {
  border-radius: 12px;
  padding: 16px;
  background: linear-gradient(135deg, #eef2ff 0%, #f6f8ff 100%);
  border: 1px solid #e0e7ff;
}

.budget-label {
  font-size: 12px;
  color: #5b6785;
}

.budget-num {
  margin-top: 6px;
  font-size: 26px;
  font-weight: 800;
  color: #2743c4;
  letter-spacing: -0.5px;
}

.budget-num small {
  margin-left: 4px;
  font-size: 12px;
  font-weight: 500;
  color: #6a7aa0;
}

.side-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 14px;
  text-align: center;
}

.side-stat {
  padding: 8px 2px;
  border-radius: 10px;
  background: #f8faff;
}

.side-stat b {
  display: block;
  font-size: 16px;
  color: var(--ink);
  font-weight: 700;
}

.side-stat span {
  font-size: 11px;
  color: var(--ink-3);
}

.att-box {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  border-radius: 10px;
  background: #f6f9ff;
  border: 1px solid #e3eafc;
  color: var(--primary);
}

.att-info {
  display: flex;
  flex-direction: column;
  line-height: 1.4;
}

.att-info b {
  font-size: 13px;
  color: var(--ink);
}

.att-info a {
  font-size: 12px;
}

.att-empty {
  font-size: 12px;
  color: var(--ink-3);
  line-height: 1.7;
}

.tip-card {
  background: #fbfcff;
}

.tip-title {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-2);
  margin-bottom: 6px;
}

.tip-card p {
  margin: 0;
  font-size: 12px;
  color: var(--ink-3);
  line-height: 1.75;
}

@media (max-width: 1100px) {
  .detail-grid {
    grid-template-columns: 1fr;
  }
  .col-side {
    flex-direction: row;
    flex-wrap: wrap;
  }
  .col-side > .panel {
    flex: 1;
    min-width: 260px;
  }
}

@media (max-width: 640px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
  .info-item.span-2 {
    grid-column: span 1;
  }
}
</style>

<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h2>论文管理</h2>
        <p>维护论文成果信息，可关联所属科研项目、标记代表性成果，并支持按项目类别/状态、年份与代表性筛选。</p>
      </div>
      <el-button v-if="canAdd" type="primary" :icon="Plus" @click="onCreate">新增论文</el-button>
    </div>

    <!-- 查询区 -->
    <div class="panel filter-bar">
      <el-input
        v-model="query.keyword"
        placeholder="标题 / 作者 / 期刊 / DOI / 项目名称 模糊搜索"
        clearable
        :prefix-icon="Search"
        style="width: 250px"
        @keyup.enter="onSearch"
        @clear="onSearch"
      />
      <el-select v-model="query.projectId" placeholder="所属项目" clearable filterable @change="onSearch" style="width: 220px">
        <el-option
          v-for="p in projects"
          :key="p.projectId"
          :label="`${p.projectId} ${p.projectName}`"
          :value="p.projectId"
        />
      </el-select>
      <el-select v-model="query.category" placeholder="项目类别" clearable @change="onSearch" style="width: 130px">
        <el-option v-for="c in CATEGORIES" :key="c" :label="c" :value="c" />
      </el-select>
      <el-select v-model="query.status" placeholder="项目状态" clearable @change="onSearch" style="width: 130px">
        <el-option v-for="s in STATUSES" :key="s" :label="s" :value="s" />
      </el-select>
      <el-select v-model="query.isRepresentative" placeholder="成果类型" clearable @change="onSearch" style="width: 135px">
        <el-option label="代表性成果" value="true" />
        <el-option label="普通成果" value="false" />
      </el-select>
      <el-select v-model="query.year" placeholder="发表年份" clearable @change="onSearch" style="width: 120px">
        <el-option v-for="y in years" :key="y" :label="`${y} 年`" :value="y" />
      </el-select>
      <el-button type="primary" :icon="Search" @click="onSearch">查询</el-button>
      <el-button :icon="RefreshLeft" @click="onReset">重置</el-button>
    </div>

    <!-- 表格 -->
    <div class="panel table-panel">
      <el-table
        v-loading="loading"
        :data="rows"
        @sort-change="onSortChange"
        :default-sort="{ prop: 'createTime', order: 'descending' }"
        row-key="paperId"
      >
        <el-table-column label="论文标题" prop="title" min-width="220" sortable="custom" show-overflow-tooltip>
          <template #default="{ row }">
            <a class="title-link" @click.prevent="showDetail(row)">{{ row.title }}</a>
          </template>
        </el-table-column>
        <el-table-column label="作者" prop="authors" min-width="112" show-overflow-tooltip />
        <el-table-column label="期刊 / 会议" prop="journal" min-width="140" show-overflow-tooltip>
          <template #default="{ row }">{{ row.journal || '—' }}</template>
        </el-table-column>
        <el-table-column label="年份" prop="publicationYear" width="80" align="center" sortable="custom">
          <template #default="{ row }">{{ row.publicationYear || '—' }}</template>
        </el-table-column>
        <el-table-column label="所属项目" min-width="170" show-overflow-tooltip>
          <template #default="{ row }">
            <router-link v-if="row.projectId" :to="`/projects/${row.projectId}`" class="proj-link">
              <span class="proj-id">{{ row.projectId }}</span>{{ row.projectName }}
            </router-link>
            <span v-else class="muted">未关联项目</span>
          </template>
        </el-table-column>
        <el-table-column label="代表性" width="76" align="center">
          <template #default="{ row }">
            <span v-if="row.isRepresentative" class="rep-tag">代表性</span>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="148" fixed="right" align="center">
          <template #default="{ row }">
            <div class="op-cell">
              <el-button link type="primary" @click="showDetail(row)">详情</el-button>
              <el-button v-if="canEdit" link type="primary" @click="onEdit(row)">编辑</el-button>
              <el-button v-if="canDelete" link type="danger" @click="onDelete(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
        <template #empty>
          <el-empty description="没有找到符合条件的论文" :image-size="90" />
        </template>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="query.pageNum"
          v-model:page-size="query.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          background
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="onPageSizeChange"
          @current-change="loadData"
        />
      </div>
    </div>

    <PaperForm ref="formRef" @saved="loadData" />

    <!-- 论文详情 -->
    <el-dialog v-model="detailVisible" title="论文详情" width="720px">
      <div v-if="detail" class="paper-detail">
        <div class="pd-title">{{ detail.title }}</div>
        <div class="pd-tags">
          <span v-if="detail.isRepresentative" class="rep-tag">代表性成果</span>
          <span v-else class="plain-tag">普通成果</span>
          <span class="plain-tag">{{ detail.publicationYear || '—' }} 年</span>
        </div>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="论文编号">{{ detail.paperId }}</el-descriptions-item>
          <el-descriptions-item label="发表年份">{{ detail.publicationYear || '—' }}</el-descriptions-item>
          <el-descriptions-item label="作者" :span="2">{{ detail.authors }}</el-descriptions-item>
          <el-descriptions-item label="期刊 / 会议" :span="2">{{ detail.journal || '—' }}</el-descriptions-item>
          <el-descriptions-item label="DOI" :span="2">
            <a v-if="detail.doi" :href="doiLink(detail.doi)" target="_blank" rel="noopener">{{ detail.doi }}</a>
            <span v-else>—</span>
          </el-descriptions-item>
          <el-descriptions-item label="所属项目" :span="2">
            <router-link v-if="detail.projectId" :to="`/projects/${detail.projectId}`" @click="detailVisible = false">
              {{ detail.projectId }} · {{ detail.projectName }}
            </router-link>
            <span v-else class="muted">未关联项目</span>
          </el-descriptions-item>
          <el-descriptions-item label="PDF 全文链接" :span="2">
            <a v-if="detail.fileUrl" :href="detail.fileUrl" target="_blank" rel="noopener" class="break-link">{{ detail.fileUrl }}</a>
            <span v-else>—</span>
          </el-descriptions-item>
          <el-descriptions-item label="创建时间" :span="2">{{ detail.createTime || '—' }}</el-descriptions-item>
        </el-descriptions>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关 闭</el-button>
        <el-button v-if="canEdit && detail" type="primary" :icon="EditPen" @click="onEditFromDetail">编 辑</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Plus, Search, RefreshLeft, EditPen } from '@element-plus/icons-vue';
import { deletePaper, getPaper, listPapers } from '/@/api/paper';
import { projectOptions } from '/@/api/project';
import { hasPerm } from '/@/utils/auth';
import { CATEGORIES, STATUSES, doiLink } from '/@/utils/format';
import PaperForm from './component/PaperForm.vue';

const formRef = ref();
const loading = ref(false);
const rows = ref<any[]>([]);
const total = ref(0);
const projects = ref<any[]>([]);
const detailVisible = ref(false);
const detail = ref<any>(null);

const canAdd = ref(hasPerm('paper:add'));
const canEdit = ref(hasPerm('paper:edit'));
const canDelete = ref(hasPerm('paper:delete'));

const currentYear = new Date().getFullYear();
const years = Array.from({ length: currentYear + 1 - 2020 + 1 }, (_, i) => currentYear + 1 - i);

const query = reactive<any>({
  pageNum: 1,
  pageSize: 10,
  keyword: '',
  projectId: '',
  category: '',
  status: '',
  isRepresentative: '',
  year: '',
  sortField: 'createTime',
  sortOrder: 'desc',
});

async function loadData() {
  loading.value = true;
  try {
    const params: any = {
      pageNum: query.pageNum,
      pageSize: query.pageSize,
      sortField: query.sortField,
      sortOrder: query.sortOrder,
    };
    Object.keys(query).forEach((k) => {
      if (!['pageNum', 'pageSize', 'sortField', 'sortOrder'].includes(k) && query[k] !== '' && query[k] !== null) {
        params[k] = query[k];
      }
    });
    const res: any = await listPapers(params);
    rows.value = res.data.data || [];
    total.value = res.data.total || 0;
  } catch (e) {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

function onSearch() {
  query.pageNum = 1;
  loadData();
}

function onReset() {
  query.keyword = '';
  query.projectId = '';
  query.category = '';
  query.status = '';
  query.isRepresentative = '';
  query.year = '';
  query.sortField = 'createTime';
  query.sortOrder = 'desc';
  query.pageNum = 1;
  loadData();
}

function onSortChange({ prop, order }: any) {
  if (!order) {
    query.sortField = 'createTime';
    query.sortOrder = 'desc';
  } else {
    query.sortField = prop === 'publicationYear' ? 'year' : prop;
    query.sortOrder = order === 'ascending' ? 'asc' : 'desc';
  }
  loadData();
}

function onPageSizeChange() {
  query.pageNum = 1;
  loadData();
}

function onCreate() {
  formRef.value?.open();
}

function onEdit(row: any) {
  formRef.value?.open(row);
}

async function showDetail(row: any) {
  try {
    const res: any = await getPaper(row.paperId);
    detail.value = res.data;
    detailVisible.value = true;
  } catch (e) {
    // 拦截器已提示
  }
}

function onEditFromDetail() {
  const current = detail.value;
  detailVisible.value = false;
  formRef.value?.open(current);
}

async function onDelete(row: any) {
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
    ElMessage.success('删除成功');
    if (rows.value.length === 1 && query.pageNum > 1) query.pageNum -= 1;
    loadData();
  } catch (e) {
    // 拦截器已提示
  }
}

onMounted(async () => {
  loadData();
  try {
    const res: any = await projectOptions();
    projects.value = res.data || [];
  } catch (e) {
    projects.value = [];
  }
});
</script>

<style scoped>
.title-link {
  color: var(--ink);
  font-weight: 500;
  cursor: pointer;
}

.title-link:hover {
  color: var(--primary);
}

.proj-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--ink-2);
  font-size: 12.5px;
}

.proj-link:hover {
  color: var(--primary);
}

.proj-id {
  padding: 1px 6px;
  border-radius: 5px;
  background: #f1f4fb;
  color: #5b6785;
  font-size: 11px;
  font-family: 'Consolas', monospace;
  flex-shrink: 0;
}

.muted {
  color: #a7b0c5;
}

.rep-tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 6px;
  background: #fff4e5;
  color: #b54708;
  font-size: 11.5px;
  font-weight: 600;
}

.plain-tag {
  display: inline-block;
  padding: 2px 9px;
  border-radius: 6px;
  background: #f1f4fb;
  color: #5b6785;
  font-size: 11.5px;
}

.pd-title {
  font-size: 17px;
  font-weight: 700;
  line-height: 1.5;
  color: var(--ink);
  margin-bottom: 10px;
}

.pd-tags {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.break-link {
  word-break: break-all;
}

.op-cell {
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
}

.op-cell .el-button + .el-button {
  margin-left: 6px;
}
</style>

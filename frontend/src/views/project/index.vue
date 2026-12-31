<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h2>科研项目</h2>
        <p>管理科研项目的立项信息、经费预算、执行状态与结题附件，点击项目可查看关联论文。</p>
      </div>
      <el-button v-if="canAdd" type="primary" :icon="Plus" @click="onCreate">新增项目</el-button>
    </div>

    <!-- 查询区 -->
    <div class="panel filter-bar">
      <el-input
        v-model="query.keyword"
        placeholder="项目名称 / 编号模糊搜索"
        clearable
        :prefix-icon="Search"
        @keyup.enter="onSearch"
        @clear="onSearch"
      />
      <el-select v-model="query.category" placeholder="项目类别" clearable @change="onSearch">
        <el-option v-for="c in CATEGORIES" :key="c" :label="c" :value="c" />
      </el-select>
      <el-select v-model="query.status" placeholder="项目状态" clearable @change="onSearch">
        <el-option v-for="s in STATUSES" :key="s" :label="s" :value="s" />
      </el-select>
      <el-select v-model="query.leader" placeholder="项目负责人" clearable filterable @change="onSearch">
        <el-option v-for="u in users" :key="u.username" :label="u.nickName" :value="u.username" />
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
        row-key="projectId"
      >
        <el-table-column label="项目编号" prop="projectId" width="118" fixed="left">
          <template #default="{ row }">
            <router-link class="id-link" :to="`/projects/${row.projectId}`">{{ row.projectId }}</router-link>
          </template>
        </el-table-column>
        <el-table-column label="项目名称" prop="projectName" min-width="180" show-overflow-tooltip>
          <template #default="{ row }">
            <router-link class="name-link" :to="`/projects/${row.projectId}`">{{ row.projectName }}</router-link>
            <el-tooltip v-if="row.attachment" content="该项目已上传附件" placement="top">
              <a class="att-icon" :href="`/api/v1/files/${row.attachment}`" target="_blank" rel="noopener" @click.stop>
                <el-icon><Paperclip /></el-icon>
              </a>
            </el-tooltip>
          </template>
        </el-table-column>
        <el-table-column label="类别" width="84" align="center">
          <template #default="{ row }">
            <span :class="categoryClass(row.category)">{{ row.category }}</span>
          </template>
        </el-table-column>
        <el-table-column label="负责人" width="98">
          <template #default="{ row }">
            <div class="leader-cell">
              <b>{{ row.leaderName }}</b>
              <small>{{ row.leaderDept || '—' }}</small>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="开始日期" prop="startDate" width="106" sortable="custom" />
        <el-table-column label="结束日期" prop="endDate" width="106" sortable="custom">
          <template #default="{ row }">{{ row.endDate || '—' }}</template>
        </el-table-column>
        <el-table-column label="经费/万元" prop="budget" width="104" align="right" sortable="custom">
          <template #default="{ row }">
            <span class="money">{{ formatMoney(row.budget) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="92" align="center">
          <template #default="{ row }">
            <span :class="statusClass(row.status)">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column label="论文" width="56" align="center">
          <template #default="{ row }">
            <span class="paper-count" :class="{ zero: !row.paperCount }">{{ row.paperCount }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="148" fixed="right" align="center">
          <template #default="{ row }">
            <div class="op-cell">
              <el-button link type="primary" @click="router.push(`/projects/${row.projectId}`)">查看</el-button>
              <el-button v-if="canEdit" link type="primary" @click="onEdit(row)">编辑</el-button>
              <el-button v-if="canDelete" link type="danger" @click="onDelete(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
        <template #empty>
          <el-empty description="没有找到符合条件的科研项目" :image-size="90" />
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

    <ProjectForm ref="formRef" @saved="loadData" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Plus, Search, RefreshLeft, Paperclip } from '@element-plus/icons-vue';
import { deleteProject, listProjects } from '/@/api/project';
import { userOptions } from '/@/api/dashboard';
import { hasPerm } from '/@/utils/auth';
import { CATEGORIES, STATUSES, categoryClass, formatMoney, statusClass } from '/@/utils/format';
import ProjectForm from './component/ProjectForm.vue';

const router = useRouter();
const formRef = ref();
const loading = ref(false);
const rows = ref<any[]>([]);
const total = ref(0);
const users = ref<any[]>([]);

const canAdd = ref(hasPerm('project:add'));
const canEdit = ref(hasPerm('project:edit'));
const canDelete = ref(hasPerm('project:delete'));

const query = reactive({
  pageNum: 1,
  pageSize: 10,
  keyword: '',
  category: '',
  status: '',
  leader: '',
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
    if (query.keyword.trim()) params.keyword = query.keyword.trim();
    if (query.category) params.category = query.category;
    if (query.status) params.status = query.status;
    if (query.leader) params.leader = query.leader;
    const res: any = await listProjects(params);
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
  query.category = '';
  query.status = '';
  query.leader = '';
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
    query.sortField = prop;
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

async function onDelete(row: any) {
  try {
    await ElMessageBox.confirm(
      `确定删除项目「${row.projectName}」（${row.projectId}）吗？关联论文将保留但解除项目关联。`,
      '删除确认',
      { type: 'warning', confirmButtonText: '确定删除', cancelButtonText: '取消', confirmButtonClass: 'el-button--danger' }
    );
  } catch (e) {
    return;
  }
  try {
    await deleteProject(row.projectId);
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
    const res: any = await userOptions();
    users.value = res.data || [];
  } catch (e) {
    users.value = [];
  }
});
</script>

<style scoped>
.id-link {
  font-family: 'JetBrains Mono', 'Consolas', monospace;
  font-size: 12.5px;
  font-weight: 600;
}

.name-link {
  color: var(--ink);
  font-weight: 500;
}

.name-link:hover {
  color: var(--primary);
}

.leader-cell {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}

.leader-cell b {
  font-size: 13px;
  font-weight: 600;
}

.leader-cell small {
  font-size: 11px;
  color: var(--ink-3);
}

.money {
  font-variant-numeric: tabular-nums;
  font-weight: 600;
  color: var(--ink);
}

.paper-count {
  display: inline-grid;
  place-items: center;
  min-width: 24px;
  height: 22px;
  padding: 0 7px;
  border-radius: 7px;
  background: var(--primary-soft);
  color: var(--primary);
  font-size: 12px;
  font-weight: 700;
}

.paper-count.zero {
  background: #f2f4f7;
  color: #98a2b3;
}

.att-icon {
  color: var(--primary);
  font-size: 15px;
  display: inline-flex;
  margin-left: 5px;
  vertical-align: -2px;
}

.op-cell {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  white-space: nowrap;
}

.op-cell .el-button + .el-button {
  margin-left: 6px;
}

.muted {
  color: #c0c8da;
}
</style>

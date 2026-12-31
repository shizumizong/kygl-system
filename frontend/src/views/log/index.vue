<template>
  <div class="page">
    <div class="page-head">
      <div>
        <h2>操作日志</h2>
        <p>记录登录、新增、修改、删除、上传附件等关键操作，最新记录同步展示在首页看板“近期动态”。</p>
      </div>
    </div>

    <div class="panel filter-bar">
      <el-input
        v-model="query.keyword"
        placeholder="模块 / 操作人 / 接口路径模糊搜索"
        clearable
        :prefix-icon="Search"
        @keyup.enter="onSearch"
        @clear="onSearch"
      />
      <el-select v-model="query.businessType" placeholder="操作类型" clearable @change="onSearch" style="width: 150px">
        <el-option v-for="t in BUSINESS_TYPES" :key="t.value" :label="t.label" :value="t.value" />
      </el-select>
      <el-button type="primary" :icon="Search" @click="onSearch">查询</el-button>
      <el-button :icon="RefreshLeft" @click="onReset">重置</el-button>
    </div>

    <div class="panel table-panel">
      <el-table v-loading="loading" :data="rows" row-key="operId">
        <el-table-column label="操作时间" prop="createTime" width="168" />
        <el-table-column label="模块" prop="title" width="110">
          <template #default="{ row }">
            <span class="module-chip">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="86" align="center">
          <template #default="{ row }">
            <el-tag :type="businessTagType(row.businessType)" effect="light" size="small" round>
              {{ row.businessLabel }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作人" prop="operName" width="100" />
        <el-table-column label="请求" min-width="230" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="method-chip">{{ row.method }}</span>
            <span class="url-text">{{ row.operUrl }}</span>
          </template>
        </el-table-column>
        <el-table-column label="IP" prop="operIp" width="120" />
        <el-table-column label="操作描述" prop="operParam" min-width="260" show-overflow-tooltip>
          <template #default="{ row }">{{ row.operParam || '—' }}</template>
        </el-table-column>
        <template #empty>
          <el-empty description="暂无操作日志" :image-size="90" />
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
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue';
import { Search, RefreshLeft } from '@element-plus/icons-vue';
import { listLogs } from '/@/api/dashboard';
import { BUSINESS_TYPES, businessTagType } from '/@/utils/format';

const loading = ref(false);
const rows = ref<any[]>([]);
const total = ref(0);

const query = reactive<any>({
  pageNum: 1,
  pageSize: 10,
  keyword: '',
  businessType: '',
});

async function loadData() {
  loading.value = true;
  try {
    const params: any = { pageNum: query.pageNum, pageSize: query.pageSize };
    if (query.keyword.trim()) params.keyword = query.keyword.trim();
    if (query.businessType !== '' && query.businessType !== null) params.businessType = query.businessType;
    const res: any = await listLogs(params);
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
  query.businessType = '';
  query.pageNum = 1;
  loadData();
}

function onPageSizeChange() {
  query.pageNum = 1;
  loadData();
}

onMounted(loadData);
</script>

<style scoped>
.module-chip {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--primary-soft);
  color: #2743c4;
  font-size: 12px;
  font-weight: 600;
}

.method-chip {
  display: inline-block;
  min-width: 46px;
  margin-right: 7px;
  padding: 1px 6px;
  border-radius: 5px;
  background: #f1f4fb;
  color: #5b6785;
  font-family: 'Consolas', monospace;
  font-size: 11px;
  text-align: center;
}

.url-text {
  color: var(--ink-2);
  font-size: 12.5px;
}
</style>

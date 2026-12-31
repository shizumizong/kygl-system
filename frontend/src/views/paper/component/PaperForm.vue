<template>
  <el-dialog
    v-model="visible"
    :title="mode === 'create' ? '新增论文' : '编辑论文'"
    width="720px"
    :close-on-click-modal="false"
    @closed="onClosed"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
      <el-row :gutter="18">
        <el-col :span="24">
          <el-form-item label="论文标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入论文标题" maxlength="200" show-word-limit />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="作者列表" prop="authors">
            <el-input v-model="form.authors" placeholder="多位作者请用英文逗号分隔，如：张三, 李四" maxlength="200" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="发表期刊/会议" prop="journal">
            <el-input v-model="form.journal" placeholder="如：计算机学报" maxlength="100" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="发表年份" prop="publication_year">
            <el-select v-model="form.publication_year" placeholder="请选择发表年份" style="width: 100%">
              <el-option v-for="y in years" :key="y" :label="`${y} 年`" :value="y" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="DOI 号" prop="doi">
            <el-input v-model="form.doi" placeholder="如：10.11897/SP.J.1016.2026.01001" maxlength="50" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="所属项目" prop="project_id">
            <el-select v-model="form.project_id" placeholder="可不关联项目" clearable filterable style="width: 100%">
              <el-option
                v-for="p in projects"
                :key="p.projectId"
                :label="`${p.projectId} ${p.projectName}`"
                :value="p.projectId"
              />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="PDF 全文链接" prop="file_url">
            <el-input v-model="form.file_url" placeholder="请输入论文 PDF 全文链接（可选）" maxlength="200" />
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="代表性成果" prop="is_representative">
            <div class="switch-line">
              <el-switch v-model="form.is_representative" />
              <span>{{ form.is_representative ? '是，标记为代表性成果' : '否，普通成果' }}</span>
            </div>
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>

    <template #footer>
      <span class="dialog-footer">
        <el-button @click="visible = false">取 消</el-button>
        <el-button type="primary" :loading="submitting" @click="onSubmit">
          {{ mode === 'create' ? '新增论文' : '保存修改' }}
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { ElMessage } from 'element-plus';
import type { FormInstance, FormRules } from 'element-plus';
import { createPaper, updatePaper } from '/@/api/paper';
import { projectOptions } from '/@/api/project';

const emit = defineEmits(['saved']);

const visible = ref(false);
const mode = ref<'create' | 'edit'>('create');
const submitting = ref(false);
const formRef = ref<FormInstance>();
const projects = ref<any[]>([]);
let currentId = 0;

const currentYear = new Date().getFullYear();
const years = Array.from({ length: currentYear + 2 - 2000 + 1 }, (_, i) => currentYear + 1 - i);

const defaultForm = () => ({
  title: '',
  authors: '',
  journal: '',
  publication_year: currentYear,
  doi: '',
  project_id: '',
  file_url: '',
  is_representative: false,
});

const form = reactive<any>(defaultForm());

const rules: FormRules = {
  title: [{ required: true, message: '请输入论文标题', trigger: 'blur' }],
  authors: [{ required: true, message: '请输入作者列表', trigger: 'blur' }],
  publication_year: [{ required: true, message: '请选择发表年份', trigger: 'change' }],
};

async function loadProjects() {
  try {
    const res: any = await projectOptions();
    projects.value = res.data || [];
  } catch (e) {
    projects.value = [];
  }
}

async function open(paper?: any, presetProjectId?: string) {
  mode.value = paper ? 'edit' : 'create';
  currentId = paper?.paperId || 0;
  Object.assign(form, defaultForm());
  if (paper) {
    Object.assign(form, {
      title: paper.title,
      authors: paper.authors,
      journal: paper.journal || '',
      publication_year: paper.publicationYear || currentYear,
      doi: paper.doi || '',
      project_id: paper.projectId || '',
      file_url: paper.fileUrl || '',
      is_representative: !!paper.isRepresentative,
    });
  } else if (presetProjectId) {
    form.project_id = presetProjectId;
  }
  await loadProjects();
  visible.value = true;
  setTimeout(() => formRef.value?.clearValidate(), 0);
}

async function onSubmit() {
  if (!formRef.value) return;
  try {
    await formRef.value.validate();
  } catch (e) {
    return;
  }
  submitting.value = true;
  try {
    const payload = {
      title: form.title,
      authors: form.authors,
      journal: form.journal || null,
      publication_year: form.publication_year || null,
      doi: form.doi || null,
      project_id: form.project_id || null,
      file_url: form.file_url || null,
      is_representative: !!form.is_representative,
    };
    if (mode.value === 'create') {
      await createPaper(payload);
      ElMessage.success('新增论文成功');
    } else {
      await updatePaper(currentId, payload);
      ElMessage.success('修改论文成功');
    }
    visible.value = false;
    emit('saved');
  } catch (e) {
    // 错误已由拦截器提示
  } finally {
    submitting.value = false;
  }
}

function onClosed() {
  formRef.value?.resetFields();
  Object.assign(form, defaultForm());
}

defineExpose({ open });
</script>

<style scoped>
.switch-line {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: #5b6785;
}
</style>

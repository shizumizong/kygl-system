<template>
  <el-dialog
    v-model="visible"
    :title="mode === 'create' ? '新增科研项目' : '编辑科研项目'"
    width="720px"
    :close-on-click-modal="false"
    @closed="onClosed"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="96px" class="project-form">
      <el-row :gutter="18">
        <el-col :span="12">
          <el-form-item label="项目编号" prop="project_id">
            <el-input
              v-model="form.project_id"
              placeholder="如 KY-2026-001"
              :disabled="mode === 'edit'"
              maxlength="20"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="项目类别" prop="category">
            <el-select v-model="form.category" placeholder="请选择项目类别" style="width: 100%">
              <el-option v-for="c in CATEGORIES" :key="c" :label="c" :value="c" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="24">
          <el-form-item label="项目名称" prop="project_name">
            <el-input v-model="form.project_name" placeholder="请输入项目名称" maxlength="100" show-word-limit />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="项目负责人" prop="leader">
            <el-select v-model="form.leader" placeholder="请选择负责人" filterable style="width: 100%">
              <el-option
                v-for="u in users"
                :key="u.username"
                :label="`${u.nickName}（${u.deptName}）`"
                :value="u.username"
              />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="项目状态" prop="status">
            <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
              <el-option v-for="s in STATUSES" :key="s" :label="s" :value="s" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="开始日期" prop="start_date">
            <el-date-picker
              v-model="form.start_date"
              type="date"
              value-format="YYYY-MM-DD"
              placeholder="选择开始日期"
              style="width: 100%"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="结束日期" prop="end_date">
            <el-date-picker
              v-model="form.end_date"
              type="date"
              value-format="YYYY-MM-DD"
              placeholder="选择结束日期"
              style="width: 100%"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="经费预算" prop="budget">
            <div class="budget-line">
              <el-input-number
                v-model="form.budget"
                :min="0"
                :max="9999999999.99"
                :precision="2"
                :step="1"
                controls-position="right"
                style="width: 100%"
              />
              <span class="unit-tip">万元</span>
            </div>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="附件">
            <div v-if="mode === 'edit'" class="upload-line">
              <el-upload
                :show-file-list="false"
                :http-request="doUpload"
                :before-upload="beforeUpload"
                accept=".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.zip,.rar,.png,.jpg,.jpeg"
              >
                <el-button :loading="uploading" :icon="Upload">上传附件</el-button>
              </el-upload>
              <a
                v-if="form.attachment"
                class="att-link"
                :href="`/api/v1/files/${form.attachment}`"
                target="_blank"
                rel="noopener"
              >
                <el-icon><Paperclip /></el-icon>查看已上传附件
              </a>
            </div>
            <span v-else class="unit-tip">创建项目后可上传附件</span>
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>

    <template #footer>
      <span class="dialog-footer">
        <el-button @click="visible = false">取 消</el-button>
        <el-button type="primary" :loading="submitting" @click="onSubmit">
          {{ mode === 'create' ? '创建项目' : '保存修改' }}
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue';
import { ElMessage } from 'element-plus';
import type { FormInstance, FormRules } from 'element-plus';
import { Upload, Paperclip } from '@element-plus/icons-vue';
import { createProject, updateProject, uploadAttachment } from '/@/api/project';
import { userOptions } from '/@/api/dashboard';
import { CATEGORIES, STATUSES } from '/@/utils/format';

const emit = defineEmits(['saved']);

const visible = ref(false);
const mode = ref<'create' | 'edit'>('create');
const submitting = ref(false);
const uploading = ref(false);
const formRef = ref<FormInstance>();
const users = ref<any[]>([]);
let currentId = '';

const defaultForm = () => ({
  project_id: '',
  project_name: '',
  category: '',
  leader: '',
  start_date: '',
  end_date: '',
  budget: 0,
  status: '进行中',
  attachment: '',
});

const form = reactive<any>(defaultForm());

const validateEndDate = (_rule: any, value: string, callback: any) => {
  if (value && form.start_date && value < form.start_date) {
    callback(new Error('结束日期不能早于开始日期'));
  } else {
    callback();
  }
};

const rules: FormRules = {
  project_id: [
    { required: true, message: '请输入项目编号', trigger: 'blur' },
    { pattern: /^[A-Za-z]{2,6}-\d{4}-\d{3,4}$/, message: '格式应为 KY-2026-001', trigger: 'blur' },
  ],
  project_name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  category: [{ required: true, message: '请选择项目类别', trigger: 'change' }],
  leader: [{ required: true, message: '请选择项目负责人', trigger: 'change' }],
  status: [{ required: true, message: '请选择项目状态', trigger: 'change' }],
  start_date: [{ required: true, message: '请选择开始日期', trigger: 'change' }],
  end_date: [{ validator: validateEndDate, trigger: 'change' }],
  budget: [{ required: true, message: '请输入经费预算', trigger: 'blur' }],
};

async function open(project?: any) {
  mode.value = project ? 'edit' : 'create';
  currentId = project?.projectId || '';
  Object.assign(form, defaultForm());
  if (project) {
    Object.assign(form, {
      project_id: project.projectId,
      project_name: project.projectName,
      category: project.category,
      leader: project.leader,
      start_date: project.startDate || '',
      end_date: project.endDate || '',
      budget: Number(project.budget || 0),
      status: project.status,
      attachment: project.attachment || '',
    });
  }
  visible.value = true;
  if (!users.value.length) {
    try {
      const res: any = await userOptions();
      users.value = res.data || [];
    } catch (e) {
      users.value = [];
    }
  }
  setTimeout(() => formRef.value?.clearValidate(), 0);
}

function beforeUpload(file: File) {
  const max = 10 * 1024 * 1024;
  if (file.size > max) {
    ElMessage.error('附件大小不能超过 10MB');
    return false;
  }
  return true;
}

async function doUpload(options: any) {
  const file: File = options.file;
  uploading.value = true;
  try {
    const res: any = await uploadAttachment(currentId, file);
    form.attachment = res.data.attachment;
    ElMessage.success('附件上传成功');
    emit('saved');
  } catch (e) {
    // 错误已由拦截器提示
  } finally {
    uploading.value = false;
  }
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
    const payload: any = {
      project_name: form.project_name,
      category: form.category,
      leader: form.leader,
      start_date: form.start_date,
      end_date: form.end_date || null,
      budget: Number(form.budget || 0),
      status: form.status,
      attachment: form.attachment || null,
    };
    if (mode.value === 'create') {
      payload.project_id = (form.project_id || '').trim().toUpperCase();
      await createProject(payload);
      ElMessage.success('新增项目成功');
    } else {
      await updateProject(currentId, payload);
      ElMessage.success('修改项目成功');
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
.project-form :deep(.el-form-item__label) {
  color: #4a5878;
  font-weight: 500;
}

.budget-line {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.unit-tip {
  font-size: 12px;
  color: #8692ad;
  white-space: nowrap;
}

.upload-line {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.att-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12.5px;
}
</style>

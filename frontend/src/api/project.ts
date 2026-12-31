import request from '/@/utils/request';

export function listProjects(params: any) {
  return request.get('/projects', { params });
}

export function getProject(projectId: string) {
  return request.get(`/projects/${projectId}`);
}

export function createProject(data: any) {
  return request.post('/projects', data);
}

export function updateProject(projectId: string, data: any) {
  return request.put(`/projects/${projectId}`, data);
}

export function deleteProject(projectId: string) {
  return request.delete(`/projects/${projectId}`);
}

export function projectOptions() {
  return request.get('/projects/options');
}

export function uploadAttachment(projectId: string, file: File) {
  const formData = new FormData();
  formData.append('file', file);
  return request.post(`/projects/${projectId}/attachment`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
}

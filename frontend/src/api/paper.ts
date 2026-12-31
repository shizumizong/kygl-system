import request from '/@/utils/request';

export function listPapers(params: any) {
  return request.get('/papers', { params });
}

export function getPaper(paperId: number) {
  return request.get(`/papers/${paperId}`);
}

export function createPaper(data: any) {
  return request.post('/papers', data);
}

export function updatePaper(paperId: number, data: any) {
  return request.put(`/papers/${paperId}`, data);
}

export function deletePaper(paperId: number) {
  return request.delete(`/papers/${paperId}`);
}

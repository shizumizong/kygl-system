import request from '/@/utils/request';

export function getOverview() {
  return request.get('/dashboard/overview');
}

export function listLogs(params: any) {
  return request.get('/logs', { params });
}

export function userOptions() {
  return request.get('/users/options');
}

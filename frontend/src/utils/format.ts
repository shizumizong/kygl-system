export const CATEGORIES = ['国家级', '省部级', '横向', '校级'];
export const STATUSES = ['进行中', '已结题', '延期', '终止'];

export function statusClass(status: string): string {
  switch (status) {
    case '进行中':
      return 'pill status-ongoing';
    case '已结题':
      return 'pill status-done';
    case '延期':
      return 'pill status-delay';
    case '终止':
      return 'pill status-stop';
    default:
      return 'pill cat-default';
  }
}

export function categoryClass(category: string): string {
  switch (category) {
    case '国家级':
      return 'pill cat-national';
    case '省部级':
      return 'pill cat-provincial';
    case '横向':
      return 'pill cat-horizontal';
    case '校级':
      return 'pill cat-school';
    default:
      return 'pill cat-default';
  }
}

export function formatMoney(value: number | string | null | undefined): string {
  const num = Number(value || 0);
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export const BUSINESS_TYPES = [
  { value: 0, label: '其他' },
  { value: 1, label: '新增' },
  { value: 2, label: '修改' },
  { value: 3, label: '删除' },
  { value: 4, label: '登录' },
  { value: 5, label: '上传' },
  { value: 6, label: '退出' },
];

export function businessLabel(type: number): string {
  return BUSINESS_TYPES.find((t) => t.value === type)?.label || '其他';
}

export function businessTagType(type: number): string {
  switch (type) {
    case 1:
      return 'success';
    case 2:
      return 'primary';
    case 3:
      return 'danger';
    case 4:
      return 'info';
    case 5:
      return 'warning';
    default:
      return 'info';
  }
}

export function doiLink(doi: string): string {
  if (!doi) return '';
  return doi.startsWith('http') ? doi : `https://doi.org/${doi}`;
}

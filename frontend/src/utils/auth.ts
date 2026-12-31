import { Session } from '/@/utils/storage';

export interface UserInfo {
  userId: number;
  username: string;
  nickName: string;
  deptName?: string;
  roles: string[];
  roleNames?: string[];
  permissions: string[];
}

// 登录态保存在 sessionStorage（刷新页面保持、关闭标签页失效），与模板 Session 工具一致
const TOKEN_KEY = 'token';
const USER_KEY = 'userInfo';

export function getToken(): string {
  return Session.get(TOKEN_KEY) || '';
}

export function getUser(): UserInfo | null {
  return Session.get(USER_KEY) || null;
}

export function setAuth(token: string, user: UserInfo) {
  Session.set(TOKEN_KEY, token);
  Session.set(USER_KEY, user);
}

export function updateUser(user: UserInfo) {
  Session.set(USER_KEY, user);
}

export function clearAuth() {
  Session.remove(TOKEN_KEY);
  Session.remove(USER_KEY);
}

export function isAdmin(): boolean {
  const user = getUser();
  return !!user && (user.roles || []).includes('admin');
}

export function hasPerm(perm: string): boolean {
  const user = getUser();
  if (!user) return false;
  if ((user.roles || []).includes('admin')) return true;
  return (user.permissions || []).includes(perm);
}

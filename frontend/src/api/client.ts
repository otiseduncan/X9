export type AvatarState = 'idle' | 'listening' | 'thinking' | 'speaking' | 'error';

export interface ApprovalCard {
  id: string;
  operation: string;
  target: string;
  files_affected: string[];
  risk_level: string;
  destructive: boolean;
  local_mutation: boolean;
  external_mutation: boolean;
  command_or_action_preview: string;
  rollback_plan: string;
  status: string;
  created_at: string;
}

export interface ChatResponse {
  response: string;
  route: string;
  avatar_state: AvatarState;
  receipts: Array<Record<string, unknown>>;
  approval?: ApprovalCard;
}

const apiBase = import.meta.env.VITE_API_BASE || '';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init
  });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

export function sendChat(message: string, voice = false) {
  return request<ChatResponse>('/api/chat', { method: 'POST', body: JSON.stringify({ message, voice }) });
}

export function getStatus() {
  return Promise.all([
    request<Record<string, unknown>>('/api/health'),
    request<Record<string, unknown>>('/api/models/status'),
    request<Record<string, unknown>>('/api/brain/status'),
    request<Record<string, unknown>>('/api/continuity/status'),
    request<Record<string, unknown>>('/api/github/status'),
    request<Record<string, unknown>>('/api/self-build/status')
  ]);
}

export function applySelfBuild(approval_id: string) {
  return request<Record<string, unknown>>('/api/self-build/apply', {
    method: 'POST',
    body: JSON.stringify({ approval_id })
  });
}

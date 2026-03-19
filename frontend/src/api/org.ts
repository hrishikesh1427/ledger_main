import { apiClient } from './client'
import type { OrgMember, OrgResponse } from '@/types'

export const orgApi = {
  get: () => apiClient.get<OrgResponse>('/org').then((r) => r.data),

  update: (data: { name?: string; slug?: string }) =>
    apiClient.patch<OrgResponse>('/org', data).then((r) => r.data),

  getMembers: () =>
    apiClient.get<OrgMember[]>('/org/members').then((r) => r.data),

  inviteMember: (data: { email: string; role: string }) =>
    apiClient.post('/org/members', data).then((r) => r.data),
}

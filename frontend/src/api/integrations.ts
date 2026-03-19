import { apiClient } from './client'
import type { Integration, IntegrationAuthURL } from '@/types'

export const integrationsApi = {
  list: () =>
    apiClient.get<Integration[]>('/integrations').then((r) => r.data),

  get: (id: string) =>
    apiClient.get<Integration>(`/integrations/${id}`).then((r) => r.data),

  getSlackAuthUrl: () =>
    apiClient
      .get<IntegrationAuthURL>('/integrations/slack/auth')
      .then((r) => r.data),

  disconnect: (id: string) =>
    apiClient
      .post(`/integrations/${id}/disconnect`)
      .then((r) => r.data),

  sync: (id: string) =>
    apiClient
      .post(`/integrations/${id}/sync`)
      .then((r) => r.data),

  updateConfig: (id: string, config: Record<string, unknown>) =>
    apiClient
      .put(`/integrations/${id}/config`, config)
      .then((r) => r.data),
}

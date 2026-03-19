import { apiClient } from './client'
import type {
  Client,
  ClientCreate,
  Commitment,
  HealthScore,
  PaginatedResponse,
} from '@/types'

export interface ClientsQuery {
  page?: number
  limit?: number
  status?: string
  search?: string
}

export const clientsApi = {
  list: (params: ClientsQuery = {}) =>
    apiClient
      .get<PaginatedResponse<Client>>('/clients', { params })
      .then((r) => r.data),

  get: (id: string) =>
    apiClient.get<Client>(`/clients/${id}`).then((r) => r.data),

  create: (data: ClientCreate) =>
    apiClient.post<Client>('/clients', data).then((r) => r.data),

  update: (id: string, data: Partial<ClientCreate>) =>
    apiClient.patch<Client>(`/clients/${id}`, data).then((r) => r.data),

  delete: (id: string) =>
    apiClient.delete(`/clients/${id}`).then((r) => r.data),

  getCommitments: (id: string) =>
    apiClient
      .get<Commitment[]>(`/clients/${id}/commitments`)
      .then((r) => r.data),

  getHealth: (id: string) =>
    apiClient
      .get<HealthScore[]>(`/clients/${id}/health`)
      .then((r) => r.data),
}

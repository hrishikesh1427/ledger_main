import { apiClient } from './client'
import type { FeedbackRequest, Query, QueryRequest } from '@/types'

export const queriesApi = {
  submit: (data: QueryRequest) =>
    apiClient.post<Query>('/query', data).then((r) => r.data),

  history: () =>
    apiClient.get<Query[]>('/query/history').then((r) => r.data),

  get: (id: string) =>
    apiClient.get<Query>(`/query/${id}`).then((r) => r.data),

  feedback: (id: string, data: FeedbackRequest) =>
    apiClient
      .post<Query>(`/query/${id}/feedback`, data)
      .then((r) => r.data),
}

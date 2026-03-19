import { apiClient } from './client'
import type { GoogleAuthURL, TokenResponse } from '@/types'

export const authApi = {
  register: (data: {
    email: string
    password: string
    full_name: string
    org_name: string
  }) => apiClient.post<TokenResponse>('/auth/register', data).then((r) => r.data),

  login: (data: { email: string; password: string }) =>
    apiClient.post<TokenResponse>('/auth/login', data).then((r) => r.data),

  refresh: (refresh_token: string) =>
    apiClient
      .post<TokenResponse>('/auth/refresh', { refresh_token })
      .then((r) => r.data),

  getGoogleAuthUrl: () =>
    apiClient.get<GoogleAuthURL>('/auth/google').then((r) => r.data),
}

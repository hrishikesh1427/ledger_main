// Auth
export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface GoogleAuthURL {
  auth_url: string
}

// User & Org
export interface UserResponse {
  id: string
  email: string
  full_name: string
  role: 'owner' | 'admin' | 'member'
  is_active: boolean
  avatar_url?: string
  org_id: string
}

export interface OrgResponse {
  id: string
  name: string
  slug: string
  plan: string
}

export interface OrgMember {
  id: string
  email: string
  full_name: string
  role: string
  is_active: boolean
}

// Clients
export type ClientStatus = 'active' | 'inactive' | 'churned' | 'prospect'

export interface Client {
  id: string
  org_id: string
  name: string
  status: ClientStatus
  primary_contact?: string
  contact_email?: string
  description?: string
  metadata?: Record<string, unknown>
}

export interface ClientCreate {
  name: string
  status?: ClientStatus
  primary_contact?: string
  contact_email?: string
  description?: string
}

export interface Commitment {
  id: string
  client_id: string
  title: string
  description?: string
  status: 'open' | 'in_progress' | 'done' | 'cancelled'
  due_date?: string
  source?: string
  assigned_to?: string
}

export interface HealthScore {
  id: string
  client_id: string
  score: number
  category: string
  explanation?: string
  factors?: Record<string, unknown>
  scored_at: string
}

// Pagination
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  limit: number
  pages: number
}

// Queries / RAG
export type QueryStatus = 'pending' | 'processing' | 'completed' | 'failed'

export interface Query {
  id: string
  question: string
  answer?: string
  sources?: unknown[]
  status: QueryStatus
  feedback_rating?: number
  feedback_text?: string
  client_id?: string
  created_at?: string
}

export interface QueryRequest {
  question: string
  client_id?: string
}

export interface FeedbackRequest {
  rating: number
  text?: string
}

// Integrations
export type IntegrationStatus = 'active' | 'inactive' | 'error' | 'pending'

export interface Integration {
  id: string
  org_id: string
  provider: string
  status: IntegrationStatus
  config?: Record<string, unknown>
  external_id?: string
  error_message?: string
}

export interface IntegrationAuthURL {
  auth_url: string
}

// Alert
export interface Alert {
  id: string
  alert_type: string
  severity: 'low' | 'medium' | 'high' | 'critical'
  title: string
  description?: string
  client_id?: string
  is_read: boolean
  is_resolved: boolean
  created_at?: string
}

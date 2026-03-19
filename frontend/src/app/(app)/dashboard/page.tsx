'use client'

import { useQuery } from '@tanstack/react-query'
import Link from 'next/link'
import { format } from 'date-fns'
import { clientsApi } from '@/api/clients'
import { queriesApi } from '@/api/queries'
import { Card } from '@/components/ui/Card'
import { Badge, statusVariant } from '@/components/ui/Badge'
import { PageSpinner } from '@/components/ui/Spinner'

function StatCard({ label, value, sub }: { label: string; value: string | number; sub?: string }) {
  return (
    <Card className="flex flex-col gap-1">
      <p className="text-xs font-medium text-slate-400 uppercase tracking-wide">{label}</p>
      <p className="text-3xl font-semibold text-slate-900 font-mono mt-1">{value}</p>
      {sub && <p className="text-xs text-slate-400">{sub}</p>}
    </Card>
  )
}

export default function DashboardPage() {
  const { data: clients, isLoading: loadingClients } = useQuery({
    queryKey: ['clients', { page: 1, limit: 100 }],
    queryFn: () => clientsApi.list({ page: 1, limit: 100 }),
  })

  const { data: queries, isLoading: loadingQueries } = useQuery({
    queryKey: ['query-history'],
    queryFn: queriesApi.history,
  })

  if (loadingClients || loadingQueries) return <PageSpinner />

  const total = clients?.total ?? 0
  const active = clients?.items.filter((c) => c.status === 'active').length ?? 0
  const recent = queries?.slice(0, 5) ?? []

  return (
    <div className="space-y-6 animate-slide-up">
      <div>
        <h1 className="text-xl font-semibold text-slate-800">Overview</h1>
        <p className="text-sm text-slate-400 mt-0.5">Your agency at a glance.</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Clients" value={total} />
        <StatCard label="Active Clients" value={active} />
        <StatCard label="Queries" value={queries?.length ?? 0} sub="all time" />
        <StatCard label="Active Rate" value={total ? `${Math.round((active / total) * 100)}%` : '—'} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card padding={false}>
          <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-700">Recent Queries</h2>
            <Link href="/queries" className="text-xs text-accent hover:underline font-medium">View all</Link>
          </div>
          {recent.length === 0 ? (
            <div className="px-5 py-8 text-center text-sm text-slate-400">No queries yet.</div>
          ) : (
            <ul className="divide-y divide-slate-50">
              {recent.map((q) => (
                <li key={q.id} className="px-5 py-3.5">
                  <p className="text-sm text-slate-700 truncate font-medium">{q.question}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <Badge variant={statusVariant(q.status)}>{q.status}</Badge>
                    {q.created_at && (
                      <span className="text-xs text-slate-400 font-mono">
                        {format(new Date(q.created_at), 'MMM d, HH:mm')}
                      </span>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card padding={false}>
          <div className="px-5 py-4 border-b border-slate-100 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-700">Recent Clients</h2>
            <Link href="/clients" className="text-xs text-accent hover:underline font-medium">View all</Link>
          </div>
          {!clients?.items.length ? (
            <div className="px-5 py-8 text-center text-sm text-slate-400">No clients yet.</div>
          ) : (
            <ul className="divide-y divide-slate-50">
              {clients.items.slice(0, 5).map((c) => (
                <li key={c.id}>
                  <Link href={`/clients/${c.id}`} className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50 transition-colors">
                    <div>
                      <p className="text-sm font-medium text-slate-700">{c.name}</p>
                      <p className="text-xs text-slate-400 mt-0.5">{c.contact_email ?? c.primary_contact ?? '—'}</p>
                    </div>
                    <Badge variant={statusVariant(c.status)}>{c.status}</Badge>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  )
}

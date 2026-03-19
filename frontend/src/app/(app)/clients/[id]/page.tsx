'use client'

import { use } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { format } from 'date-fns'
import toast from 'react-hot-toast'
import { clientsApi } from '@/api/clients'
import { Badge, statusVariant } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { PageSpinner } from '@/components/ui/Spinner'

function ScoreBar({ score }: { score: number }) {
  const pct = Math.min(100, Math.max(0, score * 100))
  const color = pct >= 70 ? 'bg-emerald-400' : pct >= 40 ? 'bg-amber-400' : 'bg-red-400'
  return (
    <div className="flex items-center gap-3">
      <div className="flex-1 h-1.5 bg-slate-100 rounded-full overflow-hidden">
        <div className={`h-full rounded-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs font-mono text-slate-600 w-10 text-right">{pct.toFixed(0)}</span>
    </div>
  )
}

export default function ClientDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params)
  const router = useRouter()
  const qc = useQueryClient()

  const { data: client, isLoading } = useQuery({
    queryKey: ['client', id],
    queryFn: () => clientsApi.get(id),
  })

  const { data: commitments } = useQuery({
    queryKey: ['client-commitments', id],
    queryFn: () => clientsApi.getCommitments(id),
  })

  const { data: health } = useQuery({
    queryKey: ['client-health', id],
    queryFn: () => clientsApi.getHealth(id),
  })

  const deleteMutation = useMutation({
    mutationFn: () => clientsApi.delete(id),
    onSuccess: () => {
      toast.success('Client deleted')
      qc.invalidateQueries({ queryKey: ['clients'] })
      router.push('/clients')
    },
    onError: () => toast.error('Failed to delete'),
  })

  if (isLoading) return <PageSpinner />
  if (!client) return <div className="text-center py-16 text-slate-400">Client not found.</div>

  return (
    <div className="space-y-6 animate-slide-up max-w-4xl">
      <div className="flex items-center gap-2 text-sm text-slate-400">
        <Link href="/clients" className="hover:text-slate-600">Clients</Link>
        <span>/</span>
        <span className="text-slate-700 font-medium">{client.name}</span>
      </div>

      <Card>
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-3 mb-3 flex-wrap">
              <h1 className="text-xl font-semibold text-slate-800">{client.name}</h1>
              <Badge variant={statusVariant(client.status)}>{client.status}</Badge>
            </div>
            <div className="grid grid-cols-2 gap-x-8 gap-y-2 text-sm">
              {client.primary_contact && (
                <div>
                  <span className="text-xs text-slate-400 uppercase tracking-wide font-medium block mb-0.5">Contact</span>
                  <span className="text-slate-700">{client.primary_contact}</span>
                </div>
              )}
              {client.contact_email && (
                <div>
                  <span className="text-xs text-slate-400 uppercase tracking-wide font-medium block mb-0.5">Email</span>
                  <a href={`mailto:${client.contact_email}`} className="text-accent font-mono text-xs hover:underline">{client.contact_email}</a>
                </div>
              )}
              {client.description && (
                <div className="col-span-2 mt-1">
                  <span className="text-xs text-slate-400 uppercase tracking-wide font-medium block mb-0.5">Description</span>
                  <span className="text-slate-600">{client.description}</span>
                </div>
              )}
            </div>
          </div>
          <Button variant="danger" size="sm" loading={deleteMutation.isPending}
            onClick={() => { if (confirm(`Delete ${client.name}?`)) deleteMutation.mutate() }}>
            Delete
          </Button>
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card padding={false}>
          <div className="px-5 py-4 border-b border-slate-100">
            <h2 className="text-sm font-semibold text-slate-700">
              Commitments{commitments && <span className="ml-2 text-xs text-slate-400 font-mono font-normal">({commitments.length})</span>}
            </h2>
          </div>
          {!commitments?.length ? (
            <div className="py-10 text-center text-sm text-slate-400">No commitments recorded.</div>
          ) : (
            <ul className="divide-y divide-slate-50">
              {commitments.map((c) => (
                <li key={c.id} className="px-5 py-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-sm font-medium text-slate-700">{c.title}</p>
                    <Badge variant={statusVariant(c.status)}>{c.status}</Badge>
                  </div>
                  {c.due_date && <p className="text-xs text-slate-400 font-mono mt-1">Due {format(new Date(c.due_date), 'MMM d, yyyy')}</p>}
                  {c.description && <p className="text-xs text-slate-500 mt-1 leading-relaxed">{c.description}</p>}
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card padding={false}>
          <div className="px-5 py-4 border-b border-slate-100">
            <h2 className="text-sm font-semibold text-slate-700">
              Health Scores{health && <span className="ml-2 text-xs text-slate-400 font-mono font-normal">({health.length})</span>}
            </h2>
          </div>
          {!health?.length ? (
            <div className="py-10 text-center text-sm text-slate-400">No health scores yet.</div>
          ) : (
            <ul className="divide-y divide-slate-50">
              {health.map((h) => (
                <li key={h.id} className="px-5 py-3.5">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-slate-700 capitalize">{h.category}</span>
                    <span className="text-xs text-slate-400 font-mono">{format(new Date(h.scored_at), 'MMM d')}</span>
                  </div>
                  <ScoreBar score={h.score} />
                  {h.explanation && <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">{h.explanation}</p>}
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  )
}

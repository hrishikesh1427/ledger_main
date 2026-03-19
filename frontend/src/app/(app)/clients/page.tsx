'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { clientsApi } from '@/api/clients'
import type { ClientCreate, ClientStatus } from '@/types'
import { Badge, statusVariant } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { PageSpinner } from '@/components/ui/Spinner'

const STATUSES: ClientStatus[] = ['active', 'inactive', 'churned', 'prospect']

function CreateModal({ onClose, onCreate }: { onClose: () => void; onCreate: (d: ClientCreate) => void }) {
  const [form, setForm] = useState<ClientCreate>({ name: '', status: 'active', primary_contact: '', contact_email: '' })

  return (
    <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md animate-slide-up">
        <div className="px-6 py-5 border-b border-slate-100">
          <h2 className="font-semibold text-slate-800">New Client</h2>
        </div>
        <form onSubmit={(e) => { e.preventDefault(); onCreate(form) }} className="px-6 py-5 space-y-4">
          <Input label="Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Acme Corp" />
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-medium text-slate-600 uppercase tracking-wide">Status</label>
            <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value as ClientStatus })}
              className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-accent/40">
              {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <Input label="Primary Contact" value={form.primary_contact} onChange={(e) => setForm({ ...form, primary_contact: e.target.value })} placeholder="Jane Smith" />
          <Input label="Contact Email" type="email" value={form.contact_email} onChange={(e) => setForm({ ...form, contact_email: e.target.value })} placeholder="jane@acme.com" />
          <div className="flex gap-3 pt-2">
            <Button type="button" variant="ghost" onClick={onClose} className="flex-1 justify-center">Cancel</Button>
            <Button type="submit" variant="primary" className="flex-1 justify-center">Create</Button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function ClientsPage() {
  const qc = useQueryClient()
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [showCreate, setShowCreate] = useState(false)

  const { data, isLoading } = useQuery({
    queryKey: ['clients', { page, search, status: statusFilter }],
    queryFn: () => clientsApi.list({ page, limit: 20, search, status: statusFilter }),
  })

  const createMutation = useMutation({
    mutationFn: clientsApi.create,
    onSuccess: () => { toast.success('Client created'); qc.invalidateQueries({ queryKey: ['clients'] }); setShowCreate(false) },
    onError: () => toast.error('Failed to create client'),
  })

  return (
    <div className="space-y-5 animate-slide-up">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-slate-800">Clients</h1>
          <p className="text-sm text-slate-400 mt-0.5">{data?.total ?? 0} total</p>
        </div>
        <Button variant="primary" onClick={() => setShowCreate(true)}>
          <svg viewBox="0 0 20 20" fill="currentColor" className="w-4 h-4">
            <path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" />
          </svg>
          New Client
        </Button>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1 max-w-sm">
          <svg viewBox="0 0 20 20" fill="currentColor" className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400">
            <path fillRule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clipRule="evenodd" />
          </svg>
          <input value={search} onChange={(e) => { setSearch(e.target.value); setPage(1) }} placeholder="Search clients..."
            className="w-full rounded-lg border border-slate-200 bg-white pl-9 pr-3 py-2.5 text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-accent/40" />
        </div>
        <select value={statusFilter} onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
          className="rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-accent/40">
          <option value="">All statuses</option>
          {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
      </div>

      <Card padding={false}>
        {isLoading ? <PageSpinner /> : !data?.items.length ? (
          <div className="py-16 text-center text-sm text-slate-400">No clients found.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-100 bg-slate-50/60">
                  {['Name', 'Status', 'Contact', 'Email', ''].map((h, i) => (
                    <th key={i} className={`text-left px-5 py-3 text-xs font-semibold text-slate-500 uppercase tracking-wide ${i === 2 ? 'hidden md:table-cell' : ''} ${i === 3 ? 'hidden lg:table-cell' : ''}`}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-50">
                {data.items.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50/70 transition-colors group">
                    <td className="px-5 py-3.5 font-medium text-slate-800">{c.name}</td>
                    <td className="px-5 py-3.5"><Badge variant={statusVariant(c.status)}>{c.status}</Badge></td>
                    <td className="px-5 py-3.5 text-slate-500 hidden md:table-cell">{c.primary_contact ?? '—'}</td>
                    <td className="px-5 py-3.5 text-slate-500 font-mono text-xs hidden lg:table-cell">{c.contact_email ?? '—'}</td>
                    <td className="px-5 py-3.5 text-right">
                      <Link href={`/clients/${c.id}`} className="text-xs text-accent font-medium opacity-0 group-hover:opacity-100 transition-opacity">View →</Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {data && data.pages > 1 && (
          <div className="px-5 py-3 border-t border-slate-100 flex items-center justify-between">
            <p className="text-xs text-slate-400 font-mono">Page {data.page} of {data.pages}</p>
            <div className="flex gap-2">
              <Button size="sm" variant="ghost" disabled={page === 1} onClick={() => setPage((p) => p - 1)}>← Prev</Button>
              <Button size="sm" variant="ghost" disabled={page >= data.pages} onClick={() => setPage((p) => p + 1)}>Next →</Button>
            </div>
          </div>
        )}
      </Card>

      {showCreate && <CreateModal onClose={() => setShowCreate(false)} onCreate={(d) => createMutation.mutate(d)} />}
    </div>
  )
}

'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { format } from 'date-fns'
import toast from 'react-hot-toast'
import { queriesApi } from '@/api/queries'
import type { Query } from '@/types'
import { Badge, statusVariant } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { PageSpinner, Spinner } from '@/components/ui/Spinner'

function FeedbackButtons({ query }: { query: Query }) {
  const qc = useQueryClient()
  const [voted, setVoted] = useState<1 | -1 | null>(
    query.feedback_rating != null ? (query.feedback_rating > 0 ? 1 : -1) : null
  )

  const mutation = useMutation({
    mutationFn: (rating: number) => queriesApi.feedback(query.id, { rating }),
    onSuccess: (_, rating) => { setVoted(rating as 1 | -1); qc.invalidateQueries({ queryKey: ['query-history'] }) },
    onError: () => toast.error('Failed to submit feedback'),
  })

  return (
    <div className="flex items-center gap-1">
      {([1, -1] as const).map((v) => (
        <button key={v} onClick={() => mutation.mutate(v)} disabled={mutation.isPending}
          className={`p-1.5 rounded-lg transition-colors ${voted === v
            ? v === 1 ? 'text-emerald-600 bg-emerald-50' : 'text-red-600 bg-red-50'
            : v === 1 ? 'text-slate-400 hover:text-emerald-600 hover:bg-emerald-50' : 'text-slate-400 hover:text-red-600 hover:bg-red-50'
          }`}>
          {v === 1 ? (
            <svg viewBox="0 0 20 20" fill="currentColor" className="w-4 h-4">
              <path d="M2 10.5a1.5 1.5 0 113 0v6a1.5 1.5 0 01-3 0v-6zM6 10.333v5.43a2 2 0 001.106 1.79l.05.025A4 4 0 008.943 18h5.416a2 2 0 001.962-1.608l1.2-6A2 2 0 0015.56 8H12V4a2 2 0 00-2-2 1 1 0 00-1 1v.667a4 4 0 01-.8 2.4L6.8 7.933a4 4 0 00-.8 2.4z" />
            </svg>
          ) : (
            <svg viewBox="0 0 20 20" fill="currentColor" className="w-4 h-4">
              <path d="M18 9.5a1.5 1.5 0 11-3 0v-6a1.5 1.5 0 013 0v6zM14 9.667v-5.43a2 2 0 00-1.105-1.79l-.05-.025A4 4 0 0011.055 2H5.64a2 2 0 00-1.962 1.608l-1.2 6A2 2 0 004.44 12H8v4a2 2 0 002 2 1 1 0 001-1v-.667a4 4 0 01.8-2.4l1.4-1.866a4 4 0 00.8-2.4z" />
            </svg>
          )}
        </button>
      ))}
    </div>
  )
}

function QueryCard({ q }: { q: Query }) {
  const [expanded, setExpanded] = useState(false)
  return (
    <div className="border border-slate-100 rounded-xl bg-white shadow-sm overflow-hidden">
      <button onClick={() => setExpanded((p) => !p)} className="w-full text-left px-5 py-4 hover:bg-slate-50/60 transition-colors">
        <div className="flex items-start justify-between gap-3">
          <p className="text-sm font-medium text-slate-800 leading-snug">{q.question}</p>
          <div className="flex items-center gap-2 flex-shrink-0">
            <Badge variant={statusVariant(q.status)}>{q.status}</Badge>
            <svg viewBox="0 0 20 20" fill="currentColor" className={`w-4 h-4 text-slate-400 transition-transform ${expanded ? 'rotate-180' : ''}`}>
              <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
            </svg>
          </div>
        </div>
        {q.created_at && <p className="text-xs text-slate-400 font-mono mt-1">{format(new Date(q.created_at), 'MMM d, yyyy · HH:mm')}</p>}
      </button>
      {expanded && q.answer && (
        <div className="px-5 pb-4 pt-0 border-t border-slate-100">
          <p className="text-sm text-slate-600 leading-relaxed whitespace-pre-wrap mt-3">{q.answer}</p>
          <div className="flex items-center justify-between mt-3 pt-3 border-t border-slate-50">
            <span className="text-xs text-slate-400">Was this helpful?</span>
            <FeedbackButtons query={q} />
          </div>
        </div>
      )}
      {expanded && (q.status === 'pending' || q.status === 'processing') && (
        <div className="px-5 pb-4 border-t border-slate-100 pt-3">
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <Spinner className="w-4 h-4" />
            <span>Processing your query...</span>
          </div>
        </div>
      )}
    </div>
  )
}

export default function QueriesPage() {
  const qc = useQueryClient()
  const [question, setQuestion] = useState('')

  const { data: history, isLoading } = useQuery({
    queryKey: ['query-history'],
    queryFn: queriesApi.history,
    refetchInterval: (query) => {
      const hasProcessing = query.state.data?.some((q) => q.status === 'pending' || q.status === 'processing')
      return hasProcessing ? 3000 : false
    },
  })

  const submitMutation = useMutation({
    mutationFn: queriesApi.submit,
    onSuccess: () => { setQuestion(''); qc.invalidateQueries({ queryKey: ['query-history'] }); toast.success('Query submitted') },
    onError: () => toast.error('Failed to submit query'),
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!question.trim()) return
    submitMutation.mutate({ question: question.trim() })
  }

  return (
    <div className="space-y-6 animate-slide-up max-w-3xl">
      <div>
        <h1 className="text-xl font-semibold text-slate-800">Queries</h1>
        <p className="text-sm text-slate-400 mt-0.5">Ask questions about your clients and operations.</p>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="space-y-3">
          <label className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Ask a question</label>
          <textarea value={question} onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleSubmit(e as unknown as React.FormEvent) }}
            placeholder="e.g. Which clients haven't been contacted in 30 days?" rows={3}
            className="w-full rounded-lg border border-slate-200 bg-slate-50/50 px-3 py-2.5 text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-accent/40 focus:border-accent/60 resize-none" />
          <div className="flex items-center justify-between">
            <p className="text-xs text-slate-400">⌘ + Enter to submit</p>
            <Button type="submit" variant="primary" loading={submitMutation.isPending} disabled={!question.trim()}>Ask</Button>
          </div>
        </form>
      </Card>

      <div>
        <h2 className="text-sm font-semibold text-slate-600 mb-3">Query History</h2>
        {isLoading ? <PageSpinner /> : !history?.length ? (
          <div className="text-center py-10 text-sm text-slate-400">No queries yet. Ask something above.</div>
        ) : (
          <div className="space-y-3">{history.map((q) => <QueryCard key={q.id} q={q} />)}</div>
        )}
      </div>
    </div>
  )
}

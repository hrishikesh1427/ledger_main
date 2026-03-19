'use client'

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { integrationsApi } from '@/api/integrations'
import type { Integration } from '@/types'
import { Badge, statusVariant } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { PageSpinner } from '@/components/ui/Spinner'

const SLACK_ICON = (
  <svg viewBox="0 0 24 24" className="w-6 h-6" fill="currentColor">
    <path d="M5.042 15.165a2.528 2.528 0 01-2.52 2.523A2.528 2.528 0 010 15.165a2.527 2.527 0 012.522-2.52h2.52v2.52zm1.271 0a2.527 2.527 0 012.521-2.52 2.527 2.527 0 012.521 2.52v6.313A2.528 2.528 0 018.834 24a2.528 2.528 0 01-2.521-2.522v-6.313zM8.834 5.042a2.528 2.528 0 01-2.521-2.52A2.528 2.528 0 018.834 0a2.528 2.528 0 012.521 2.522v2.52H8.834zm0 1.271a2.528 2.528 0 012.521 2.521 2.528 2.528 0 01-2.521 2.521H2.522A2.528 2.528 0 010 8.834a2.528 2.528 0 012.522-2.521h6.312zm10.122 2.521a2.528 2.528 0 012.522-2.521A2.528 2.528 0 0124 8.834a2.528 2.528 0 01-2.522 2.521h-2.522V8.834zm-1.268 0a2.528 2.528 0 01-2.523 2.521 2.527 2.527 0 01-2.52-2.521V2.522A2.527 2.527 0 0115.165 0a2.528 2.528 0 012.523 2.522v6.312zm-2.523 10.122a2.528 2.528 0 012.523 2.522A2.528 2.528 0 0115.165 24a2.527 2.527 0 01-2.52-2.522v-2.522h2.52zm0-1.268a2.527 2.527 0 01-2.52-2.523 2.526 2.526 0 012.52-2.52h6.313A2.527 2.527 0 0124 15.165a2.528 2.528 0 01-2.522 2.523h-6.313z" fill="#E01E5A" />
  </svg>
)

function IntegrationCard({ integration }: { integration: Integration }) {
  const qc = useQueryClient()
  const name = integration.provider === 'slack' ? 'Slack' : integration.provider
  const icon = integration.provider === 'slack' ? SLACK_ICON : (
    <div className="w-6 h-6 rounded bg-slate-200 flex items-center justify-center text-xs font-bold text-slate-600">
      {integration.provider[0].toUpperCase()}
    </div>
  )

  const disconnectMutation = useMutation({
    mutationFn: () => integrationsApi.disconnect(integration.id),
    onSuccess: () => { toast.success(`${name} disconnected`); qc.invalidateQueries({ queryKey: ['integrations'] }) },
    onError: () => toast.error('Failed to disconnect'),
  })

  const syncMutation = useMutation({
    mutationFn: () => integrationsApi.sync(integration.id),
    onSuccess: () => toast.success('Sync triggered'),
    onError: () => toast.error('Failed to trigger sync'),
  })

  return (
    <Card>
      <div className="flex items-start gap-4">
        <div className="mt-0.5">{icon}</div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1 flex-wrap">
            <h3 className="font-semibold text-slate-800">{name}</h3>
            <Badge variant={statusVariant(integration.status)}>{integration.status}</Badge>
          </div>
          <p className="text-sm text-slate-500 mb-3">Sync messages and channels to power RAG queries.</p>
          {integration.error_message && (
            <p className="text-xs text-red-500 bg-red-50 border border-red-100 rounded-lg px-3 py-2 mb-3 font-mono">{integration.error_message}</p>
          )}
          <div className="flex items-center gap-2 flex-wrap">
            {integration.status === 'active' && (
              <Button size="sm" variant="secondary" loading={syncMutation.isPending} onClick={() => syncMutation.mutate()}>
                <svg viewBox="0 0 20 20" fill="currentColor" className="w-3.5 h-3.5">
                  <path fillRule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clipRule="evenodd" />
                </svg>
                Sync
              </Button>
            )}
            <Button size="sm" variant="danger" loading={disconnectMutation.isPending}
              onClick={() => { if (confirm(`Disconnect ${name}?`)) disconnectMutation.mutate() }}>
              Disconnect
            </Button>
          </div>
        </div>
      </div>
    </Card>
  )
}

export default function IntegrationsPage() {
  const { data: integrations, isLoading } = useQuery({
    queryKey: ['integrations'],
    queryFn: integrationsApi.list,
  })

  const connectSlackMutation = useMutation({
    mutationFn: integrationsApi.getSlackAuthUrl,
    onSuccess: ({ auth_url }) => { window.location.href = auth_url },
    onError: () => toast.error('Failed to get Slack auth URL'),
  })

  const hasSlack = integrations?.some((i) => i.provider === 'slack')

  return (
    <div className="space-y-6 animate-slide-up max-w-2xl">
      <div>
        <h1 className="text-xl font-semibold text-slate-800">Integrations</h1>
        <p className="text-sm text-slate-400 mt-0.5">Connect your tools to power intelligent queries.</p>
      </div>

      {isLoading ? <PageSpinner /> : (
        <>
          {integrations && integrations.length > 0 && (
            <div className="space-y-4">
              <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Connected</h2>
              {integrations.map((i) => <IntegrationCard key={i.id} integration={i} />)}
            </div>
          )}

          <div className="space-y-4">
            <h2 className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Available</h2>
            {!hasSlack ? (
              <Card>
                <div className="flex items-start gap-4">
                  <div className="mt-0.5">{SLACK_ICON}</div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-slate-800 mb-1">Slack</h3>
                    <p className="text-sm text-slate-500 mb-3">Sync messages and channels to power RAG queries.</p>
                    <Button variant="primary" size="sm" loading={connectSlackMutation.isPending} onClick={() => connectSlackMutation.mutate()}>
                      Connect Slack
                    </Button>
                  </div>
                </div>
              </Card>
            ) : (
              <div className="py-8 text-center text-sm text-slate-400 border border-dashed border-slate-200 rounded-xl">
                All available integrations are connected.
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}

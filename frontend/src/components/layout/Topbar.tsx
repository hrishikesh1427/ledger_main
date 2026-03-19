'use client'

import { useQuery } from '@tanstack/react-query'
import { useRouter } from 'next/navigation'
import { orgApi } from '@/api/org'
import { useAuth } from '@/hooks/useAuth'

export function Topbar() {
  const { logout } = useAuth()
  const router = useRouter()

  const { data: org } = useQuery({
    queryKey: ['org'],
    queryFn: orgApi.get,
    staleTime: 5 * 60 * 1000,
  })

  const handleLogout = () => {
    logout()
    router.replace('/login')
  }

  return (
    <header className="h-14 bg-white border-b border-slate-100 flex items-center justify-end px-6 flex-shrink-0 gap-4">
      {org && (
        <span className="text-xs font-mono text-slate-400 bg-slate-50 border border-slate-200 px-2.5 py-1 rounded-md">
          {org.name}
        </span>
      )}
      <button
        onClick={handleLogout}
        className="flex items-center gap-2 text-sm text-slate-500 hover:text-slate-800 transition-colors"
      >
        <svg viewBox="0 0 20 20" fill="currentColor" className="w-4 h-4">
          <path fillRule="evenodd" d="M3 3a1 1 0 00-1 1v12a1 1 0 102 0V4a1 1 0 00-1-1zm10.293 9.293a1 1 0 001.414 1.414l3-3a1 1 0 000-1.414l-3-3a1 1 0 10-1.414 1.414L14.586 9H7a1 1 0 100 2h7.586l-1.293 1.293z" clipRule="evenodd" />
        </svg>
        <span className="hidden sm:inline">Logout</span>
      </button>
    </header>
  )
}

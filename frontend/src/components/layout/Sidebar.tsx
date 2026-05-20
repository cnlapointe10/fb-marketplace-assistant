'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import clsx from 'clsx'
import {
  LayoutDashboard,
  Package,
  Plus,
  Download,
  Activity,
} from 'lucide-react'

const navItems = [
  { href: '/', label: 'Dashboard', icon: LayoutDashboard },
  { href: '/items', label: 'Items', icon: Package },
  { href: '/items/new', label: 'Add Item', icon: Plus },
  { href: '/exports', label: 'Exports', icon: Download },
  { href: '/queue', label: 'Queue', icon: Activity },
]

export function Sidebar() {
  const pathname = usePathname()

  return (
    <aside className="w-56 bg-white border-r border-gray-200 flex flex-col">
      <div className="px-6 py-5 border-b border-gray-200">
        <h1 className="text-base font-semibold text-gray-900">
          Marketplace
        </h1>
        <p className="text-xs text-gray-500 mt-0.5">Listing Assistant</p>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ href, label, icon: Icon }) => {
          const active =
            href === '/' ? pathname === '/' : pathname.startsWith(href)
          return (
            <Link
              key={href}
              href={href}
              className={clsx(
                'flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors',
                active
                  ? 'bg-brand-50 text-brand-700'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              )}
            >
              <Icon
                size={16}
                className={active ? 'text-brand-600' : 'text-gray-400'}
              />
              {label}
            </Link>
          )
        })}
      </nav>
    </aside>
  )
}

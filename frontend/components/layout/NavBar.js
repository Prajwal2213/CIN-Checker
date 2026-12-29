'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import Icon from '../ui/Icon';

const links = [['/', 'Checker'], ['/methodology/', 'Methodology'], ['/privacy/', 'Privacy']];

export default function NavBar() {
  const pathname = usePathname().replace(/\/$/, '') || '/';
  return <header className="border-b border-slate-200 bg-white">
    <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-4 py-4 sm:px-6">
      <Link href="/" className="flex items-center gap-2.5 font-semibold tracking-tight text-ink" aria-label="CIN and LLPIN Checker home">
        <span className="flex h-9 w-9 items-center justify-center rounded-md bg-brand-strong text-white"><Icon name="mark" size={23}/></span>
        <span className="text-lg">CIN &amp; LLPIN <span className="hidden sm:inline">Checker</span></span>
      </Link>
      <nav aria-label="Main navigation" className="flex items-center gap-1 sm:gap-2">
        {links.map(([href, label]) => {
          const active = (href.replace(/\/$/, '') || '/') === pathname;
          return <Link key={href} href={href} aria-current={active ? 'page' : undefined}
            className={`rounded-md px-3 py-2 text-sm font-medium ${active ? 'bg-purple-50 text-[#71367f]' : 'text-slate-600 hover:bg-slate-100 hover:text-ink'}`}>{label}</Link>;
        })}
      </nav>
    </div>
  </header>;
}

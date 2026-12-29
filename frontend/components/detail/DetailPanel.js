'use client';

import { useEffect, useRef } from 'react';
import { resultText } from '../../lib/clipboard';
import CopyButton from '../ui/CopyButton';
import Icon from '../ui/Icon';
import { secondaryButton } from '../ui/styles';
import { StatusBadge } from '../results/StatusBadge';
import { CinBreakdown, LlpinBreakdown } from './Breakdown';
import CompanyDetails from './CompanyDetails';

function Issues({ title, issues, tone }) {
  if (!issues.length) return null;
  return <section className="border-t border-slate-200 pt-5">
    <h3 className="text-lg font-semibold">{title}</h3>
    <ul className="mt-3 space-y-2">{issues.map((issue, index) => <li key={`${issue.code}-${index}`} className={`rounded-md p-3 text-sm ${tone}`}>
      <p className="font-semibold">{issue.code}</p><p className="mt-1 leading-6">{issue.message}</p>
      {issue.expected && <p className="mt-1">Expected: {issue.expected}</p>}
      {issue.received != null && <p className="break-all">Received: {issue.received}</p>}
    </li>)}</ul>
  </section>;
}

export default function DetailPanel({ result, close, fetchDetails, lookupStatus, lookupError }) {
  const panel = useRef(null);
  const closeRef = useRef(close);
  closeRef.current = close;
  useEffect(() => {
    const previous = document.activeElement;
    const oldOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    panel.current?.querySelector('button')?.focus();
    function handleKey(event) {
      if (event.key === 'Escape') { event.preventDefault(); closeRef.current(); }
      if (event.key !== 'Tab') return;
      const items = [...(panel.current?.querySelectorAll('button:not([disabled]), a[href], input:not([disabled]), textarea:not([disabled]), [tabindex="0"]') || [])];
      if (!items.length) return;
      if (event.shiftKey && document.activeElement === items[0]) { event.preventDefault(); items.at(-1).focus(); }
      else if (!event.shiftKey && document.activeElement === items.at(-1)) { event.preventDefault(); items[0].focus(); }
    }
    document.addEventListener('keydown', handleKey);
    return () => { document.removeEventListener('keydown', handleKey); document.body.style.overflow = oldOverflow; previous?.focus(); };
  }, []);
  return <div className="fixed inset-0 z-40 flex justify-end bg-slate-900/35" onMouseDown={(event) => { if (event.target === event.currentTarget) close(); }}>
    <section ref={panel} role="dialog" aria-modal="true" aria-labelledby="detail-heading" className="flex h-full w-full flex-col bg-white md:max-w-lg">
      <header className="flex items-start justify-between gap-3 border-b border-slate-200 px-4 py-4 sm:px-6">
        <div><p className="text-sm text-slate-600">Line {result.line}</p><h2 id="detail-heading" className="mt-1 text-xl font-semibold">Identifier details</h2></div>
        <button type="button" onClick={close} aria-label="Close details" className={secondaryButton}><Icon name="close" size={18}/></button>
      </header>
      <div className="flex-1 space-y-5 overflow-y-auto px-4 py-5 sm:px-6">
        <div><p className="break-all font-mono text-lg font-semibold">{resultText(result)}</p>
          <div className="mt-3 flex flex-wrap items-center gap-2"><StatusBadge valid={result.is_valid} warnings={result.warnings.length}/>
            <CopyButton text={resultText(result)} label="Copy identifier" className={secondaryButton}/></div>
          {result.duplicate_of != null && <p className="mt-2 text-sm text-slate-600">Duplicate of line {result.duplicate_of}</p>}
        </div>
        {result.decoded && <section className="border-t border-slate-200 pt-5">
          <h3 className="mb-3 text-lg font-semibold">{result.type} breakdown</h3>
          {result.type === 'CIN' ? <CinBreakdown details={result.decoded}/> : <LlpinBreakdown details={result.decoded}/>}
        </section>}
        <Issues title="Format errors" issues={result.errors} tone="bg-red-50 text-red-900"/>
        <Issues title="Warnings" issues={result.warnings} tone="bg-amber-50 text-amber-900"/>
        <Issues title="Normalization notices" issues={result.notices} tone="bg-slate-100 text-slate-800"/>
        {result.is_valid && <CompanyDetails result={result} fetchDetails={fetchDetails} status={lookupStatus} error={lookupError}/>}
      </div>
    </section>
  </div>;
}

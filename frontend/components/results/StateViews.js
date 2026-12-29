import Icon from '../ui/Icon';
import { secondaryButton } from '../ui/styles';

export function EmptyResults({ filtered = false }) {
  return <div className="flex flex-col items-center rounded-md border border-dashed border-slate-300 bg-[#F7F8FA] px-4 py-8 text-center">
    <span className="flex h-10 w-10 items-center justify-center rounded-md bg-white text-slate-600"><Icon name={filtered ? 'search' : 'file'} size={22}/></span>
    <h3 className="mt-3 font-semibold">{filtered ? 'No matching results' : 'No results yet'}</h3>
    <p className="mt-1 max-w-md text-sm leading-6 text-slate-600">{filtered ? 'Change the search or filter to see more results.' : 'Validate an identifier to see its format status and breakdown here.'}</p>
  </div>;
}

export function LoadingResults() {
  return <div role="status" className="space-y-3 rounded-md border border-slate-200 p-5">
    <p className="text-sm font-medium text-slate-600">Checking identifiers…</p>
    {[1, 2, 3].map((item) => <div key={item} className="h-8 animate-pulse rounded-md bg-slate-100 motion-reduce:animate-none"/>)}
  </div>;
}

export function FailureNotice({ error, retry }) {
  return <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-red-200 bg-red-50 p-4 text-red-900">
    <div><p className="font-semibold">Couldn’t validate identifiers</p><p className="mt-1 text-sm">{error} Your input has been kept.</p></div>
    <button type="button" className={secondaryButton} onClick={retry}>Try again</button>
  </div>;
}

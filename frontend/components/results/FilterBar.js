import Icon from '../ui/Icon';
import { field } from '../ui/styles';

export default function FilterBar({ filter, setFilter, query, setQuery }) {
  return <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
    <div aria-label="Filter results" role="group" className="flex flex-wrap gap-1 rounded-md bg-slate-100 p-1">
      {[['all', 'All'], ['valid', 'Valid'], ['invalid', 'Invalid']].map(([value, label]) => <button key={value} type="button" aria-pressed={filter === value}
        onClick={() => setFilter(value)} className={`rounded px-3 py-2 text-sm font-medium ${filter === value ? 'bg-white text-ink' : 'text-slate-600 hover:text-ink'}`}>{label}</button>)}
    </div>
    <div className="relative sm:w-72">
      <Icon name="search" size={17} className="pointer-events-none absolute left-3 top-3 text-slate-500"/>
      <label className="sr-only" htmlFor="result-search">Search results</label>
      <input id="result-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)}
        placeholder="Search identifier, state or class" className={`${field} pl-9`}/>
    </div>
  </div>;
}

export default function SummaryBar({ summary }) {
  const entries = [['Total', summary.total, 'text-ink'], ['Format valid', summary.valid, 'text-green-800'],
    ['Invalid', summary.invalid, 'text-red-800'], ['Duplicates', summary.duplicates, 'text-ink']];
  return <dl className="grid grid-cols-2 divide-x divide-y divide-slate-200 overflow-hidden rounded-md border border-slate-200 bg-white sm:grid-cols-4 sm:divide-y-0">
    {entries.map(([label, value, color]) => <div key={label} className="px-4 py-3 sm:px-5">
      <dt className="text-sm font-medium text-slate-600">{label}</dt><dd className={`mt-1 text-2xl font-semibold tabular-nums ${color}`}>{value}</dd>
    </div>)}
  </dl>;
}

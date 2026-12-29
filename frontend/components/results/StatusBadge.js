import Icon from '../ui/Icon';

export function StatusBadge({ valid, warnings = 0 }) {
  return <span className={`inline-flex flex-wrap items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold ${valid ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
    <Icon name={valid ? 'check' : 'x'} size={15}/>{valid ? 'Format valid' : 'Invalid'}
    {valid && warnings > 0 && <span className="inline-flex items-center gap-1 text-amber-800"><Icon name="alert" size={14}/> {warnings} warning{warnings === 1 ? '' : 's'}</span>}
  </span>;
}

const labels = {
  NOT_CHECKED: ['Not checked', 'info', 'bg-slate-100 text-slate-700'],
  RECORD_FOUND: ['Record found', 'check', 'bg-green-50 text-green-800'],
  RECORD_NOT_FOUND: ['No record returned', 'info', 'bg-amber-50 text-amber-800'],
  PARTIAL: ['Partial record', 'alert', 'bg-amber-50 text-amber-800'],
  SOURCE_UNAVAILABLE: ['Source unavailable', 'alert', 'bg-amber-50 text-amber-800'],
};

export function VerificationBadge({ status = 'NOT_CHECKED' }) {
  const [label, icon, color] = labels[status] || labels.NOT_CHECKED;
  return <span className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold ${color}`}><Icon name={icon} size={15}/>{label}</span>;
}

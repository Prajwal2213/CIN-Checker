import { VerificationBadge } from '../results/StatusBadge';
import { primaryButton } from '../ui/styles';
import Icon from '../ui/Icon';

const reasons = {
  TEST_KEY_SCOPE: 'This identifier is not available with the FileSure test key.',
  AUTH_FAILED: 'FileSure could not authenticate the request.',
  PAYMENT_REQUIRED: 'FileSure could not serve this request.',
  RATE_LIMITED: 'FileSure is temporarily rate limited. Try again later.',
  TIMEOUT: 'FileSure did not respond in time. You can retry.',
  SOURCE_ERROR: 'FileSure is currently unavailable. You can retry.',
  UNEXPECTED_RESPONSE: 'FileSure returned an unexpected response.',
  NOT_FOUND: 'FileSure returned no record. This does not establish whether the entity is registered.',
  HISTORICAL_IDENTIFIER: 'FileSure linked this identifier to a record through its CIN history. The current identifier may differ.',
};

export default function CompanyDetails({ result, fetchDetails, status, error }) {
  const verification = result.verification || { status: 'NOT_CHECKED' };
  const record = verification.record;
  const fields = record ? [
    ['Name', record.name], ['Status', record.status], ['Class', record.company_class],
    ['Incorporation date', record.incorporation_date], ['Registered address', record.registered_address],
    ['Authorised capital', record.capital?.authorised], ['Paid-up capital', record.capital?.paid_up],
    ['Obligated contribution', record.capital?.obligated_contribution],
  ].filter(([, value]) => value != null && value !== '') : [];
  return <section aria-labelledby="company-heading" className="border-t border-slate-200 pt-5">
    <h3 id="company-heading" className="text-lg font-semibold">Company details</h3>
    <p className="mt-1 text-sm leading-6 text-slate-600">FileSure is contacted only when you request details for this result.</p>
    <div className="mt-3"><VerificationBadge status={verification.status}/></div>
    {verification.reason && <p className="mt-2 text-sm leading-6 text-amber-800">{reasons[verification.reason] || 'The source returned a limited response.'}</p>}
    {fields.length > 0 && <div className="mt-4 rounded-md border border-slate-200 p-4">
      <p className="text-sm font-semibold">From FileSure</p>
      {verification.as_of && <p className="mt-1 text-xs text-slate-600">Source updated {verification.as_of}</p>}
      {verification.fetched_at && <p className="mt-1 text-xs text-slate-600">Fetched {new Date(verification.fetched_at).toLocaleString()}</p>}
      <dl className="mt-3 space-y-3">{fields.map(([label, value]) => <div key={label}>
        <dt className="text-xs font-medium text-slate-600">{label}</dt><dd className="mt-0.5 break-words text-sm">{value}</dd>
      </div>)}</dl>
    </div>}
    {error && <p role="alert" className="mt-3 text-sm text-red-700">{error}</p>}
    {result.is_valid && <button type="button" className={`${primaryButton} mt-4`} disabled={status === 'loading'} onClick={() => fetchDetails(result)}>
      <Icon name="link" size={16}/>{status === 'loading' ? 'Fetching details…' : 'Fetch company details'}
    </button>}
  </section>;
}

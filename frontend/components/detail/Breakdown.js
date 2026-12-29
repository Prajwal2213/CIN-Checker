function SegmentBlock({ label, code, description }) {
  return <div className="rounded-md border border-slate-200 bg-[#F7F8FA] p-3">
    <dt className="text-xs font-medium text-slate-600">{label}</dt>
    <dd className="mt-1 break-all font-mono text-sm font-semibold text-ink">{code}</dd>
    {description && <dd className="mt-1 text-sm text-slate-600">{description}</dd>}
  </div>;
}

export function CinBreakdown({ details }) {
  const segments = [
    ['Listing status', details.listing_status.code, details.listing_status.label],
    ['Industry code', details.industry_code, 'Numeric code only'],
    ['State or ROC', details.state.code, details.state.label],
    ['Incorporation year', details.year, null],
    ['Company class', details.company_class.code, details.company_class.label],
    ['Registration number', details.registration_number, null],
  ];
  return <dl className="grid gap-2 sm:grid-cols-2">{segments.map(([label, code, description]) =>
    <SegmentBlock key={label} label={label} code={code} description={description}/>)}</dl>;
}

export function LlpinBreakdown({ details }) {
  return <><dl className="grid grid-cols-3 gap-2">
    <SegmentBlock label="Letters" code={details.letters}/><SegmentBlock label="Separator" code="-"/><SegmentBlock label="Number" code={details.number}/>
  </dl><p className="mt-3 text-sm leading-6 text-slate-600">An LLPIN does not encode a state, year or company class.</p></>;
}

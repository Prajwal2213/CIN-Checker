import { MAX_BULK_ITEMS, parseInput } from '../../lib/parseInput';
import { field, primaryButton, secondaryButton } from '../ui/styles';
import Icon from '../ui/Icon';

const examples = {
  CIN: 'L17110MH1973PLC019786',
  LLPIN: 'AAA-1234',
  'Mixed list': 'L17110MH1973PLC019786\nAAA-1234\nINVALID123\nU72900KA2020PTC123456',
};

export default function IdentifierInput({ input, setInput, validate, clear, status, error }) {
  const count = parseInput(input).length;
  const overLimit = count > MAX_BULK_ITEMS;
  const loading = status === 'loading';
  return <section aria-labelledby="input-heading" className="rounded-md border border-slate-200 bg-[#F7F8FA] p-4 sm:p-6">
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_240px]">
      <form onSubmit={(event) => { event.preventDefault(); if (!overLimit) validate(); }}>
        <h2 id="input-heading" className="text-xl font-semibold tracking-tight">Check identifiers</h2>
        <p className="mt-1 text-sm leading-6 text-slate-600">Enter one identifier or paste a list, one per line.</p>
        <label htmlFor="identifiers" className="mt-4 block text-sm font-medium">CIN or LLPIN input</label>
        <textarea id="identifiers" value={input} onChange={(event) => setInput(event.target.value)}
          onKeyDown={(event) => { if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') { event.preventDefault(); if (!overLimit && !loading) validate(); } }}
          aria-describedby="input-help" aria-invalid={overLimit || status === 'input-error'}
          spellCheck={false} autoCapitalize="characters" rows={5}
          placeholder={'L17110MH1973PLC019786\nAAA-1234'}
          className={`${field} mt-2 resize-y font-mono leading-6`}/>
        <div id="input-help" className="mt-2 flex flex-wrap justify-between gap-2 text-sm text-slate-600">
          <span>{count} of {MAX_BULK_ITEMS} identifiers</span><span className="hidden sm:inline">Ctrl / ⌘ + Enter to check</span>
        </div>
        {(overLimit || status === 'input-error') && <p role="alert" className="mt-2 text-sm font-medium text-red-700">{overLimit ? `The limit is ${MAX_BULK_ITEMS} identifiers. Remove ${count - MAX_BULK_ITEMS} to continue.` : error}</p>}
        <div className="mt-5 flex flex-wrap gap-3">
          <button type="submit" className={primaryButton} disabled={loading || overLimit}>{loading ? 'Checking…' : 'Validate identifiers'} <Icon name="arrow" size={17}/></button>
          <button type="button" className={secondaryButton} onClick={clear}>Clear</button>
        </div>
      </form>
      <aside className="border-t border-slate-200 pt-5 lg:border-l lg:border-t-0 lg:pl-6 lg:pt-0">
        <h3 className="text-sm font-semibold">Supported formats</h3>
        <dl className="mt-3 space-y-4 text-sm">
          <div><dt className="font-semibold">CIN</dt><dd className="mt-1 text-slate-600">21 characters · Company</dd></div>
          <div><dt className="font-semibold">LLPIN</dt><dd className="mt-1 text-slate-600">3 letters, hyphen, 4 digits · LLP</dd></div>
        </dl>
        <p className="mt-5 text-sm leading-6 text-slate-600">Format checks do not establish registration or current status.</p>
      </aside>
    </div>
    <div className="mt-5 flex flex-wrap items-center gap-2 border-t border-slate-200 pt-4">
      <span className="mr-1 text-sm font-medium text-slate-600">Try an example</span>
      {Object.entries(examples).map(([label, value]) => <button key={label} type="button" onClick={() => setInput(value)}
        className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-[#71367f] hover:bg-purple-50">{label}</button>)}
    </div>
  </section>;
}

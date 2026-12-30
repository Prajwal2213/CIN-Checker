'use client';

import { useValidation } from '../hooks/useValidation';
import { filterResults } from '../lib/filters';
import { resultText } from '../lib/clipboard';
import { downloadCsv } from '../lib/csv';
import IdentifierInput from './input/IdentifierInput';
import SummaryBar from './results/SummaryBar';
import FilterBar from './results/FilterBar';
import ResultsTable from './results/ResultsTable';
import { EmptyResults, FailureNotice, LoadingResults } from './results/StateViews';
import DetailPanel from './detail/DetailPanel';
import CopyButton from './ui/CopyButton';
import { secondaryButton } from './ui/styles';

export default function Checker() {
  const { state, setInput, clear, validate, select, fetchDetails, setFilter, setQuery } = useValidation();
  const visible = filterResults(state.results, state.filter, state.query);
  const selected = state.results.find((row) => row.line === state.selectedLine);
  return <main id="main-content" className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-12">
    <section className="mb-7 max-w-3xl">
      <h1 className="text-4xl font-semibold tracking-tight text-ink sm:text-5xl">CIN &amp; LLPIN Checker</h1>
      <p className="mt-3 text-base leading-7 text-slate-600 sm:text-lg">Check identifier formats and understand what each segment means. Request record details separately when you need them.</p>
    </section>
    <IdentifierInput input={state.input} setInput={setInput} validate={validate} clear={clear} status={state.status} error={state.error}/>
    <section aria-labelledby="results-heading" className="mt-9">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div><h2 id="results-heading" className="text-2xl font-semibold tracking-tight">Results</h2>
          <p className="mt-1 text-sm text-slate-600">Format status and record lookup are shown separately.</p></div>
        {state.summary && state.status !== 'loading' && <div className="flex flex-wrap gap-2">
          <CopyButton text={state.results.map(resultText).join('\n')} label="Copy all" className={secondaryButton}/>
          <button type="button" className={secondaryButton} disabled={!visible.length} onClick={() => downloadCsv(visible)}>
            Download CSV
          </button>
        </div>}
      </div>
      <div className="space-y-4">
        {state.status === 'error' && <FailureNotice error={state.error} retry={validate}/>}
        {state.status === 'loading' ? <LoadingResults/> : state.summary ? <>
          {state.status === 'error' && <p className="text-sm text-slate-600">Previous results</p>}
          <SummaryBar summary={state.summary}/>
          <FilterBar filter={state.filter} setFilter={setFilter} query={state.query} setQuery={setQuery}/>
          <p className="text-sm text-slate-600" aria-live="polite">Showing {visible.length} of {state.summary.total} results</p>
          {visible.length ? <ResultsTable results={visible} select={select}/> : <EmptyResults filtered/>}
        </> : state.status !== 'error' && <EmptyResults/>}
      </div>
    </section>
    <section aria-labelledby="how-heading" className="mt-12 border-t border-slate-200 pt-6">
      <h2 id="how-heading" className="text-xl font-semibold tracking-tight">How it works</h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-3 sm:gap-6">
        {[['Enter identifiers', 'Paste a single CIN or LLPIN, or check up to 100 lines together.'],
          ['Review the format', 'See specific errors, warnings and the segments a valid format contains.'],
          ['Request details', 'Open a valid result and fetch a FileSure record if needed.']].map(([title, text]) => <div key={title}>
          <h3 className="text-sm font-semibold">{title}</h3><p className="mt-1 text-sm leading-6 text-slate-600">{text}</p>
        </div>)}
      </div>
    </section>
    {selected && <DetailPanel key={selected.line} result={selected} close={() => select(null)} fetchDetails={fetchDetails}
      lookupStatus={state.lookupStatus} lookupError={state.lookupError}/>}
  </main>;
}

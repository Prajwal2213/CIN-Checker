import { resultText } from '../../lib/clipboard';
import CopyButton from '../ui/CopyButton';
import Icon from '../ui/Icon';
import { StatusBadge, VerificationBadge } from './StatusBadge';

const action = 'inline-flex items-center gap-1.5 rounded-md px-2.5 py-2 text-sm font-medium text-[#71367f] hover:bg-purple-50';

function RowActions({ result, select }) {
  return <div className="flex flex-wrap items-center gap-1">
    <button type="button" className={action} onClick={() => select(result.line)} aria-label={`Details for line ${result.line}`}>Details <Icon name="chevron" size={15}/></button>
    <CopyButton text={resultText(result)} label="Copy" className={action}/>
  </div>;
}

function Identifier({ result }) {
  return <><span className="break-all font-mono text-sm font-medium">{resultText(result)}</span>
    <span className="mt-1 block text-xs text-slate-600">Line {result.line}{result.duplicate_of != null ? ` · Duplicate of line ${result.duplicate_of}` : ''}</span></>;
}

export default function ResultsTable({ results, select }) {
  return <>
    <div className="hidden overflow-x-auto rounded-md border border-slate-200 md:block">
      <table className="w-full text-left text-sm">
        <thead className="bg-[#F7F8FA] text-slate-600"><tr>
          {['Identifier', 'Type', 'Format', 'Record lookup', 'Actions'].map((title) => <th key={title} scope="col" className="px-4 py-3 font-semibold">{title}</th>)}
        </tr></thead>
        <tbody className="divide-y divide-slate-200">{results.map((result) => <tr key={result.line}>
          <td className="px-4 py-4"><Identifier result={result}/></td>
          <td className="px-4 py-4 font-medium">{result.type === 'UNKNOWN' ? 'Unknown' : result.type}</td>
          <td className="px-4 py-4"><StatusBadge valid={result.is_valid} warnings={result.warnings.length}/></td>
          <td className="px-4 py-4"><VerificationBadge status={result.verification?.status}/></td>
          <td className="px-4 py-4"><RowActions result={result} select={select}/></td>
        </tr>)}</tbody>
      </table>
    </div>
    <div className="space-y-3 md:hidden">{results.map((result) => <article key={result.line} className="rounded-md border border-slate-200 p-4">
      <Identifier result={result}/>
      <div className="mt-3 flex flex-wrap items-center gap-2"><span className="text-sm font-medium">{result.type === 'UNKNOWN' ? 'Unknown' : result.type}</span>
        <StatusBadge valid={result.is_valid} warnings={result.warnings.length}/><VerificationBadge status={result.verification?.status}/></div>
      <div className="mt-3 border-t border-slate-200 pt-2"><RowActions result={result} select={select}/></div>
    </article>)}</div>
  </>;
}

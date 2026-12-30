// CSV text formatting only. This is not a spreadsheet-safety control.
const columns = [
  ['Line', (r) => r.line],
  ['Original', (r) => r.original],
  ['Normalized', (r) => r.normalized],
  ['Type', (r) => r.type],
  ['Format valid', (r) => r.is_valid ? 'Yes' : 'No'],
  ['Listing status', (r) => r.decoded?.listing_status?.label],
  ['Industry code', (r) => r.decoded?.industry_code],
  ['State code', (r) => r.decoded?.state?.code],
  ['State', (r) => r.decoded?.state?.label],
  ['Year', (r) => r.decoded?.year],
  ['Class code', (r) => r.decoded?.company_class?.code],
  ['Class', (r) => r.decoded?.company_class?.label],
  ['Registration number', (r) => r.decoded?.registration_number],
  ['LLP letters', (r) => r.decoded?.letters],
  ['LLP number', (r) => r.decoded?.number],
  ['Errors', (r) => r.errors?.map((issue) => `${issue.code}: ${issue.message}`).join('\n')],
  ['Warnings', (r) => r.warnings?.map((issue) => `${issue.code}: ${issue.message}`).join('\n')],
  ['Verification', (r) => r.verification?.status],
];

function quoteCell(value) {
  return `"${String(value ?? '').replace(/"/g, '""')}"`;
}

export function formatCsv(results) {
  if (!results.length) return '';
  const header = columns.map(([label]) => label);
  const rows = results.map((result) => columns.map(([, read]) => read(result)));
  return '\uFEFF' + [header, ...rows].map((row) => row.map(quoteCell).join(',')).join('\r\n');
}

export function downloadCsv(results) {
  if (!results.length) return;
  const blob = new Blob([formatCsv(results)], { type: 'text/csv;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'results.csv';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 0);
}

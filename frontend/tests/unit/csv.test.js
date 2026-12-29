import { expect, test } from 'vitest';
import { formatCsv } from '../../lib/csv';
import { filterResults } from '../../lib/filters';

function parseCsv(text) {
  const rows = [];
  let row = [], cell = '', quoted = false;
  for (let i = text.charCodeAt(0) === 0xfeff ? 1 : 0; i < text.length; i += 1) {
    const char = text[i];
    if (quoted) {
      if (char === '"' && text[i + 1] === '"') { cell += '"'; i += 1; }
      else if (char === '"') quoted = false;
      else cell += char;
    } else if (char === '"') quoted = true;
    else if (char === ',') { row.push(cell); cell = ''; }
    else if (char === '\r' && text[i + 1] === '\n') {
      row.push(cell); rows.push(row); row = []; cell = ''; i += 1;
    } else cell += char;
  }
  row.push(cell); rows.push(row);
  return rows;
}

test('maps CIN, LLPIN and invalid results to named columns', () => {
  const rows = parseCsv(formatCsv([
    { line: 2, original: 'cin', normalized: 'CIN', type: 'CIN', is_valid: true,
      decoded: { listing_status: { label: 'Listed' }, industry_code: '01234', state: { code: 'MH', label: 'Maharashtra' },
        year: 2020, company_class: { code: 'PTC', label: 'Private limited company' }, registration_number: '000123' },
      errors: [], warnings: [{ code: 'EXAMPLE', message: 'Check code' }], verification: { status: 'NOT_CHECKED' } },
    { line: 3, original: 'AAA-1234', normalized: 'AAA-1234', type: 'LLPIN', is_valid: true,
      decoded: { letters: 'AAA', number: '1234' } },
    { line: 4, original: 'bad', normalized: 'BAD', type: 'UNKNOWN', is_valid: false,
      errors: [{ code: 'UNSUPPORTED_FORMAT', message: 'Unsupported format' }] },
  ]));
  const [header, ...data] = rows;
  const records = data.map((row) => Object.fromEntries(header.map((name, index) => [name, row[index]])));
  expect(records[0]).toMatchObject({ Line: '2', Original: 'cin', Normalized: 'CIN', Type: 'CIN', 'Format valid': 'Yes',
    'Listing status': 'Listed', 'Industry code': '01234', 'State code': 'MH', State: 'Maharashtra', Year: '2020',
    'Class code': 'PTC', Class: 'Private limited company', 'Registration number': '000123',
    Warnings: 'EXAMPLE: Check code', Verification: 'NOT_CHECKED' });
  expect(records[1]).toMatchObject({ 'LLP letters': 'AAA', 'LLP number': '1234', State: '' });
  expect(records[2]).toMatchObject({ 'Format valid': 'No', Errors: 'UNSUPPORTED_FORMAT: Unsupported format', Verification: '' });
});

test('preserves commas, quotes, line breaks and Unicode', () => {
  const original = 'नमस्ते, "quoted"\r\nnext line';
  const csv = formatCsv([{ line: 1, original, normalized: 'é', type: 'UNKNOWN', is_valid: false }]);
  expect(csv.charCodeAt(0)).toBe(0xfeff);
  expect(csv).toContain('"नमस्ते, ""quoted""\r\nnext line"');
  expect(parseCsv(csv)[1].slice(1, 3)).toEqual([original, 'é']);
});

test('returns no CSV for an empty selection', () => {
  expect(formatCsv([])).toBe('');
});

test('formats only the selected results', () => {
  const results = [
    { line: 1, original: 'first', normalized: 'FIRST', type: 'CIN', is_valid: true },
    { line: 2, original: 'second', normalized: 'SECOND', type: 'UNKNOWN', is_valid: false },
  ];
  const rows = parseCsv(formatCsv(filterResults(results, 'invalid', '')));
  expect(rows).toHaveLength(2);
  expect(rows[1].slice(0, 5)).toEqual(['2', 'second', 'SECOND', 'UNKNOWN', 'No']);
});

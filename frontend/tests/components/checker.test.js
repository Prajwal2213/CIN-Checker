import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import Checker from '../../components/Checker';
import { fetchCompanyDetails, validateIdentifiers } from '../../lib/apiClient';
import { downloadCsv } from '../../lib/csv';

vi.mock('../../lib/apiClient', () => ({ validateIdentifiers: vi.fn(), fetchCompanyDetails: vi.fn() }));
vi.mock('../../lib/csv', () => ({ downloadCsv: vi.fn() }));

const cin = {
  line: 1, original: 'U12345MH2020PTC123456', normalized: 'U12345MH2020PTC123456', type: 'CIN', is_valid: true,
  decoded: { listing_status: { code: 'U', label: 'Unlisted' }, industry_code: '12345', state: { code: 'MH', label: 'Maharashtra' },
    year: 2020, company_class: { code: 'PTC', label: 'Private limited company' }, registration_number: '123456' },
  errors: [], warnings: [], notices: [], duplicate_of: null, verification: { status: 'NOT_CHECKED' },
};
const llpin = { ...cin, line: 2, original: 'AAA-1234', normalized: 'AAA-1234', type: 'LLPIN', decoded: { letters: 'AAA', number: '1234' } };
const invalid = { ...cin, line: 3, original: 'INVALID123', normalized: 'INVALID123', type: 'UNKNOWN', is_valid: false, decoded: null,
  errors: [{ code: 'UNSUPPORTED_FORMAT', message: 'Only CIN and LLPIN formats are supported.', expected: 'CIN or LLPIN' }] };
const batch = { summary: { total: 3, valid: 2, invalid: 1, duplicates: 0 }, results: [cin, llpin, invalid] };

beforeEach(() => { vi.resetAllMocks(); validateIdentifiers.mockResolvedValue(batch); });
afterEach(cleanup);

async function runBatch() {
  render(<Checker/>);
  fireEvent.change(screen.getByLabelText('CIN or LLPIN input'), { target: { value: `${cin.original}\n${llpin.original}\n${invalid.original}` } });
  fireEvent.click(screen.getByRole('button', { name: 'Validate identifiers' }));
  await screen.findByText('Showing 3 of 3 results');
}

test('validates, filters and searches the returned results', async () => {
  await runBatch();
  expect(validateIdentifiers).toHaveBeenCalledTimes(1);
  expect(fetchCompanyDetails).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Invalid' }));
  expect(screen.getByText('Showing 1 of 3 results')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'All' }));
  fireEvent.change(screen.getByLabelText('Search results'), { target: { value: 'Maharashtra' } });
  expect(screen.getByText('Showing 1 of 3 results')).toBeTruthy();
  fireEvent.change(screen.getByLabelText('Search results'), { target: { value: 'no match' } });
  expect(screen.getByText('No matching results')).toBeTruthy();
});

test('opens a breakdown and requests details only on click', async () => {
  await runBatch();
  fireEvent.click(screen.getAllByRole('button', { name: 'Details for line 1' })[0]);
  const dialog = screen.getByRole('dialog', { name: 'Identifier details' });
  expect(within(dialog).getByText('CIN breakdown')).toBeTruthy();
  expect(fetchCompanyDetails).not.toHaveBeenCalled();
  fetchCompanyDetails.mockResolvedValue({ results: [{ verification: { status: 'PARTIAL', source: 'FileSure', record: { name: 'Example Company' } } }] });
  fireEvent.click(within(dialog).getByRole('button', { name: 'Fetch company details' }));
  await within(dialog).findByText('Example Company');
  expect(fetchCompanyDetails).toHaveBeenCalledTimes(1);
  fireEvent.keyDown(document, { key: 'Escape' });
  expect(screen.queryByRole('dialog')).toBeNull();
});

test('LLPIN and invalid details show their own content', async () => {
  await runBatch();
  fireEvent.click(screen.getAllByRole('button', { name: 'Details for line 2' })[0]);
  let dialog = screen.getByRole('dialog');
  expect(within(dialog).getByText('LLPIN breakdown')).toBeTruthy();
  expect(within(dialog).getByText(/does not encode a state/)).toBeTruthy();
  fireEvent.click(within(dialog).getByRole('button', { name: 'Close details' }));
  fireEvent.click(screen.getAllByRole('button', { name: 'Details for line 3' })[0]);
  dialog = screen.getByRole('dialog');
  expect(within(dialog).getByText('UNSUPPORTED_FORMAT')).toBeTruthy();
  expect(within(dialog).queryByRole('button', { name: 'Fetch company details' })).toBeNull();
});

test('keeps input after failure and allows retry', async () => {
  validateIdentifiers.mockRejectedValueOnce(new Error('API unavailable'));
  render(<Checker/>);
  const input = screen.getByLabelText('CIN or LLPIN input');
  fireEvent.change(input, { target: { value: cin.original } });
  fireEvent.click(screen.getByRole('button', { name: 'Validate identifiers' }));
  await screen.findByText(/API unavailable/);
  expect(input.value).toBe(cin.original);
  fireEvent.click(screen.getByRole('button', { name: 'Try again' }));
  await screen.findByText('Showing 3 of 3 results');
  expect(validateIdentifiers).toHaveBeenCalledTimes(2);
});

test('blocks empty and oversized input without a request', () => {
  render(<Checker/>);
  fireEvent.click(screen.getByRole('button', { name: 'Validate identifiers' }));
  expect(screen.getByRole('alert').textContent).toContain('Enter at least one');
  fireEvent.change(screen.getByLabelText('CIN or LLPIN input'), { target: { value: Array(101).fill('AAA-1234').join('\n') } });
  expect(screen.getByRole('alert').textContent).toContain('Remove 1');
  expect(screen.getByRole('button', { name: /Validate identifiers/ }).disabled).toBe(true);
  expect(validateIdentifiers).not.toHaveBeenCalled();
});

test('loads examples, supports keyboard submission and clears', async () => {
  render(<Checker/>);
  fireEvent.click(screen.getByRole('button', { name: 'Mixed list' }));
  const input = screen.getByLabelText('CIN or LLPIN input');
  expect(input.value.split('\n')).toHaveLength(4);
  fireEvent.keyDown(input, { key: 'Enter', ctrlKey: true });
  await screen.findByText('Showing 3 of 3 results');
  fireEvent.click(screen.getByRole('button', { name: 'Clear' }));
  expect(input.value).toBe('');
  expect(screen.getByText('No results yet')).toBeTruthy();
});

test('restores original line numbers after blank lines', async () => {
  validateIdentifiers.mockResolvedValue({ summary: { total: 2, valid: 2, invalid: 0, duplicates: 1 },
    results: [cin, { ...cin, line: 2, duplicate_of: 1 }] });
  render(<Checker/>);
  fireEvent.change(screen.getByLabelText('CIN or LLPIN input'), { target: { value: `\n${cin.original}\n\n${cin.original}` } });
  fireEvent.click(screen.getByRole('button', { name: 'Validate identifiers' }));
  await screen.findByText('Showing 2 of 2 results');
  expect(screen.getAllByText(/Duplicate of line 2/).length).toBeGreaterThan(0);
  await waitFor(() => expect(screen.getAllByRole('button', { name: 'Details for line 4' }).length).toBeGreaterThan(0));
});

test('shows loading and preserves the result after a lookup failure', async () => {
  let finish;
  validateIdentifiers.mockReturnValueOnce(new Promise((resolve) => { finish = resolve; }));
  render(<Checker/>);
  fireEvent.change(screen.getByLabelText('CIN or LLPIN input'), { target: { value: cin.original } });
  fireEvent.click(screen.getByRole('button', { name: 'Validate identifiers' }));
  expect(screen.getByText('Checking identifiers…')).toBeTruthy();
  finish(batch);
  await screen.findByText('Showing 3 of 3 results');
  fireEvent.click(screen.getAllByRole('button', { name: 'Details for line 1' })[0]);
  const dialog = screen.getByRole('dialog');
  fetchCompanyDetails.mockRejectedValueOnce(new Error('Lookup unavailable'));
  fireEvent.click(within(dialog).getByRole('button', { name: 'Fetch company details' }));
  await within(dialog).findByText('Lookup unavailable');
  expect(within(dialog).getByText('CIN breakdown')).toBeTruthy();
});

test('copies all results to the clipboard', async () => {
  const writeText = vi.fn().mockResolvedValue(undefined);
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
  await runBatch();
  fireEvent.click(screen.getByRole('button', { name: 'Copy all' }));
  await screen.findByText('Copied');
  expect(writeText).toHaveBeenCalledWith([cin.normalized, llpin.normalized, invalid.normalized].join('\n'));
  delete navigator.clipboard;
});

test('downloads only filtered results and disables download when none match', async () => {
  await runBatch();
  fireEvent.click(screen.getByRole('button', { name: 'Invalid' }));
  const download = screen.getByRole('button', { name: 'Download CSV' });
  fireEvent.click(download);
  expect(downloadCsv).toHaveBeenCalledWith([invalid]);
  fireEvent.change(screen.getByLabelText('Search results'), { target: { value: 'no match' } });
  expect(download.disabled).toBe(true);
});

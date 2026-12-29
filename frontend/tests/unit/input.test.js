import { expect, test } from 'vitest';
import { parseInput, restoreLineNumbers } from '../../lib/parseInput';
import { filterResults } from '../../lib/filters';

test('preserves source line numbers and duplicate references', () => {
  const lines = parseInput('\nAAA-1234\r\n \nAAA-1234');
  expect(lines.map((line) => line.line)).toEqual([2, 4]);
  expect(restoreLineNumbers([{ line: 2, duplicate_of: 1 }], lines)).toEqual([{ line: 4, duplicate_of: 2 }]);
});

test('filters by status and decoded class', () => {
  const rows = [{ is_valid: true, normalized: 'ABC', decoded: { company_class: { label: 'Private limited company' } } },
    { is_valid: false, normalized: 'XYZ' }];
  expect(filterResults(rows, 'valid', 'private')).toEqual([rows[0]]);
  expect(filterResults(rows, 'invalid', '')).toEqual([rows[1]]);
});

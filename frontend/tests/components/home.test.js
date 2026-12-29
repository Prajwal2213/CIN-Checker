import { afterEach, expect, test } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import HomePage from '../../app/page';

afterEach(cleanup);

test('renders the application heading', () => {
  render(<HomePage />);
  expect(screen.getByRole('heading', { name: 'CIN & LLPIN Checker' })).toBeTruthy();
});

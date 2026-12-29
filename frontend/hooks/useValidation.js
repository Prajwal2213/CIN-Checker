'use client';

import { useEffect, useReducer, useRef } from 'react';
import { fetchCompanyDetails, validateIdentifiers } from '../lib/apiClient';
import { MAX_BULK_ITEMS, parseInput, restoreLineNumbers } from '../lib/parseInput';

const initial = {
  input: '', status: 'idle', error: '', results: [], summary: null,
  filter: 'all', query: '', selectedLine: null, lookupStatus: 'idle', lookupError: '',
};

function reducer(state, action) {
  switch (action.type) {
    case 'input': return { ...state, input: action.value, error: state.status === 'input-error' ? '' : state.error, status: state.status === 'input-error' ? 'idle' : state.status };
    case 'input-error': return { ...state, status: 'input-error', error: action.error };
    case 'start': return { ...state, status: 'loading', error: '', selectedLine: null, lookupStatus: 'idle', lookupError: '' };
    case 'success': return { ...state, status: 'success', results: action.results, summary: action.summary, filter: 'all', query: '' };
    case 'failure': return { ...state, status: 'error', error: action.error };
    case 'clear': return { ...initial };
    case 'filter': return { ...state, filter: action.value };
    case 'query': return { ...state, query: action.value };
    case 'select': return { ...state, selectedLine: action.line, lookupStatus: 'idle', lookupError: '' };
    case 'lookup-start': return { ...state, lookupStatus: 'loading', lookupError: '' };
    case 'lookup-success': return { ...state, lookupStatus: 'success', results: state.results.map((row) => row.line === action.line ? { ...row, verification: action.verification } : row) };
    case 'lookup-error': return { ...state, lookupStatus: 'error', lookupError: action.error };
    default: return state;
  }
}

export function useValidation() {
  const [state, dispatch] = useReducer(reducer, initial);
  const validationRequest = useRef(null);
  const lookupRequest = useRef(null);
  useEffect(() => () => { validationRequest.current?.abort(); lookupRequest.current?.abort(); }, []);

  function setInput(value) { dispatch({ type: 'input', value }); }
  function clear() {
    validationRequest.current?.abort(); validationRequest.current = null;
    lookupRequest.current?.abort(); lookupRequest.current = null;
    dispatch({ type: 'clear' });
  }
  async function validate() {
    const lines = parseInput(state.input);
    if (!lines.length || lines.length > MAX_BULK_ITEMS) {
      dispatch({ type: 'input-error', error: !lines.length ? 'Enter at least one CIN or LLPIN.' : `Enter no more than ${MAX_BULK_ITEMS} identifiers.` });
      return;
    }
    validationRequest.current?.abort(); lookupRequest.current?.abort(); lookupRequest.current = null;
    const request = new AbortController(); validationRequest.current = request;
    dispatch({ type: 'start' });
    try {
      const data = await validateIdentifiers(lines, request.signal);
      if (validationRequest.current !== request) return;
      dispatch({ type: 'success', results: restoreLineNumbers(data.results, lines), summary: data.summary });
    } catch (error) {
      if (validationRequest.current === request && !request.signal.aborted) dispatch({ type: 'failure', error: error.message });
    }
  }
  function select(line) {
    lookupRequest.current?.abort(); lookupRequest.current = null;
    dispatch({ type: 'select', line });
  }
  async function fetchDetails(row) {
    lookupRequest.current?.abort();
    const request = new AbortController(); lookupRequest.current = request;
    dispatch({ type: 'lookup-start' });
    try {
      const data = await fetchCompanyDetails(row.normalized, request.signal);
      if (lookupRequest.current !== request) return;
      dispatch({ type: 'lookup-success', line: row.line, verification: data.results[0].verification });
    } catch (error) {
      if (lookupRequest.current === request && !request.signal.aborted) dispatch({ type: 'lookup-error', error: error.message });
    }
  }
  return { state, setInput, clear, validate, select, fetchDetails,
    setFilter: (value) => dispatch({ type: 'filter', value }),
    setQuery: (value) => dispatch({ type: 'query', value }) };
}

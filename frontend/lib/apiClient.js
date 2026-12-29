const BASE_URL = (process.env.NEXT_PUBLIC_API_BASE_URL || '/api/v1').replace(/\/$/, '');

async function post(path, body, { signal, timeout = 12000 } = {}) {
  const controller = new AbortController();
  const abort = () => controller.abort();
  if (signal?.aborted) controller.abort();
  signal?.addEventListener('abort', abort, { once: true });
  const timer = setTimeout(abort, timeout);
  try {
    const response = await fetch(`${BASE_URL}${path}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body), signal: controller.signal,
    });
    const envelope = await response.json();
    if (!response.ok || !envelope.success || !envelope.data) {
      throw new Error(envelope.error?.message || 'The request could not be completed.');
    }
    return envelope.data;
  } catch (error) {
    if (controller.signal.aborted) throw new Error('The request timed out or was cancelled.');
    if (error instanceof TypeError || error instanceof SyntaxError) {
      throw new Error('The API could not be reached. Please try again.');
    }
    throw error;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', abort);
  }
}

export function validateIdentifiers(lines, signal) {
  return lines.length === 1
    ? post('/validate', { identifier: lines[0].text }, { signal })
    : post('/validate/bulk', { identifiers: lines.map((line) => line.text) }, { signal });
}

export function fetchCompanyDetails(identifier, signal) {
  return post('/lookup', { identifier }, { signal, timeout: 26000 });
}

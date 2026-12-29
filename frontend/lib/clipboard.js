export async function copyText(text) {
  if (!navigator.clipboard?.writeText) throw new Error('Clipboard is unavailable in this browser.');
  await navigator.clipboard.writeText(text);
}

export function resultText(result) {
  return result.normalized || result.original;
}

export const MAX_BULK_ITEMS = 100;

export function parseInput(value) {
  return value.split(/\r?\n/).flatMap((text, index) =>
    text.trim() ? [{ text, line: index + 1 }] : []
  );
}

export function restoreLineNumbers(results, lines) {
  return results.map((result) => ({
    ...result,
    line: lines[result.line - 1]?.line ?? result.line,
    duplicate_of: result.duplicate_of == null ? null : (lines[result.duplicate_of - 1]?.line ?? result.duplicate_of),
  }));
}

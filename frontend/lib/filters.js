export function filterResults(results, filter, query) {
  const search = query.trim().toLowerCase();
  return results.filter((result) => {
    if (filter === 'valid' && !result.is_valid) return false;
    if (filter === 'invalid' && result.is_valid) return false;
    const details = result.decoded;
    const fields = [result.original, result.normalized, result.type,
      details?.state?.code, details?.state?.label,
      details?.company_class?.code, details?.company_class?.label];
    return !search || fields.some((field) => field?.toLowerCase().includes(search));
  });
}

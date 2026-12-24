/** -586 -> "586 BC", 70 -> "70 AD" */
export function formatYear(year: number | null | undefined): string {
  if (year === null || year === undefined) return 'Unknown year';
  return year < 0 ? `${-year} BC` : `${year} AD`;
}

/** Years from start to end. There is no year 0, so 457 BC to 27 AD is 483 years. */
export function yearsBetween(start: number, end: number): number {
  return end - start - (start < 0 && end > 0 ? 1 : 0);
}

/** True if any of the fields contains the query, ignoring case. */
export function multiFieldSearch(query: string, item: object, fields: string[]): boolean {
  const needle = query.trim().toLowerCase();
  if (!needle) return false;
  const record = item as Record<string, unknown>;
  return fields.some((field) =>
    [record[field]].flat().some(
      (value) => value !== null && value !== undefined && String(value).toLowerCase().includes(needle)
    )
  );
}

function download(content: string, filename: string, type: string): void {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

function csvCell(value: unknown): string {
  let text = value === null || value === undefined ? '' : String(value);
  // Stop spreadsheets from running text cells as formulas.
  if (typeof value === 'string' && /^[=+\-@\t\r]/.test(text)) text = `'${text}`;
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

export function exportToCSV(rows: object[], filename: string): void {
  if (rows.length === 0) return;
  const headers = Object.keys(rows[0]);
  const lines = rows.map((row) =>
    headers.map((header) => csvCell((row as Record<string, unknown>)[header])).join(',')
  );
  download([headers.join(','), ...lines].join('\r\n'), filename, 'text/csv;charset=utf-8');
}

export function exportToJSON(data: unknown, filename: string): void {
  download(JSON.stringify(data, null, 2), filename, 'application/json');
}

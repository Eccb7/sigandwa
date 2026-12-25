/** -586 -> "586 BC", 70 -> "AD 70" */
export function formatYear(year: number): string {
  return year < 0 ? `${-year} BC` : `AD ${year}`;
}

/** "745 to 727 BC", "480 BC", "2 BC to AD 4" */
export function formatYears(start: number, end: number | null | undefined): string {
  if (end === null || end === undefined || end === start) return formatYear(start);
  if (start < 0 && end < 0) return `${-start} to ${-end} BC`;
  if (start > 0 && end > 0) return `AD ${start} to ${end}`;
  return `${formatYear(start)} to ${formatYear(end)}`;
}

/** "exodus_to_judges" -> "Exodus to judges" */
export function label(value: string): string {
  const words = value.replace(/_/g, ' ');
  return words.charAt(0).toUpperCase() + words.slice(1);
}

export function formatP(p: number): string {
  return p < 0.001 ? 'less than 0.001' : p.toFixed(p < 0.01 ? 3 : 2);
}

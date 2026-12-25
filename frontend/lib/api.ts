import { useQuery } from '@tanstack/react-query';

const API = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1';

type Params = Record<string, string | number | undefined>;

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(API + path, init);
  } catch {
    throw new ApiError(0, 'The server cannot be reached. Is the backend running?');
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = typeof body?.detail === 'string' ? body.detail : `Error ${response.status}`;
    throw new ApiError(response.status, detail);
  }
  return response.json();
}

function withParams(path: string, params: Params): string {
  const entries = Object.entries(params).filter(([, value]) => value !== undefined && value !== '');
  if (entries.length === 0) return path;
  return `${path}?${new URLSearchParams(entries.map(([key, value]) => [key, String(value)]))}`;
}

/** Read from the API and keep the answer. A null path waits. */
export function useApi<T>(path: string | null, params: Params = {}, keepPrevious = false) {
  const url = path === null ? null : withParams(path, params);
  return useQuery<T, ApiError>({
    queryKey: [url],
    queryFn: () => request<T>(url as string),
    enabled: url !== null,
    placeholderData: keepPrevious ? (previous) => previous : undefined,
  });
}

export function postJson<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

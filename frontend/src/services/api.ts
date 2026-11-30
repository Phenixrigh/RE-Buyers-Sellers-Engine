import type { components } from '../types/api.generated';
export type Market = components['schemas']['GeographyItem'];
export type Profile = components['schemas']['MarketProfile'];
export type Job = components['schemas']['Job'];
export type JobPage = components['schemas']['JobPage'];
export type ApiData = { items?: Market[]; markets?: Profile[]; next_offset?: number | null; total?: number; snapshot_id?: string | null } & Omit<Partial<Profile>, 'snapshot_id'>;
export type Request = (path: string) => Promise<ApiData>;

export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(path);
  if (!response.ok) {
    let message = `Unable to load data (${response.status}). Check the local API.`;
    try {
      const body = await response.json();
      if (typeof body.error?.message === 'string') message = body.error.message;
    } catch { /* A proxy may return a non-JSON error; keep the safe fallback. */ }
    throw new Error(message);
  }
  return response.json();
}
export const requestApi: Request = path => getJson<ApiData>(path);
export const getJobs = () => getJson<JobPage>('/api/v1/jobs?limit=20');

export async function loadGeographies(request: Request) {
  const first = await request('/api/v1/geographies?limit=500');
  const items = [...(first.items || [])];
  const seen = new Set<number>();
  let offset = first.next_offset;
  while (offset != null) {
    if (!first.snapshot_id || seen.has(offset)) throw new Error('Invalid snapshot pagination');
    seen.add(offset);
    const next = await request(`/api/v1/geographies?limit=500&offset=${offset}&snapshot_id=${first.snapshot_id}`);
    if (next.snapshot_id !== first.snapshot_id) throw new Error('Market snapshot changed during pagination');
    items.push(...(next.items || []));
    offset = next.next_offset;
  }
  return { ...first, items };
}

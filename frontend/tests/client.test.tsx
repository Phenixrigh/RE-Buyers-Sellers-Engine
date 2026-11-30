import { expect, test, vi } from 'vitest';
import type { Request, Market } from '../src/services/api';
import { loadGeographies, requestApi } from '../src/services/api';

const market = (id: string, name: string): Market => ({ id: `county:${id}`, name, year: 2023, synthetic: true, geography: { id, type: 'county', vintage: 'unverified' } });

test('loads every page pinned to the first page snapshot', async () => {
  const calls: string[] = [];
  const request: Request = async (path: string) => {
    calls.push(path);
    return path.includes('offset=1')
      ? { items: [market('06065', 'Valley')], next_offset: null, snapshot_id: 'old' }
      : { items: [market('06037', 'Coast')], next_offset: 1, snapshot_id: 'old' };
  };
  const result = await loadGeographies(request);
  expect(result.items.map(m => m.id)).toEqual(['county:06037', 'county:06065']);
  expect(calls[1]).toContain('snapshot_id=old');
  expect(result.snapshot_id).toBe('old');
});

test('rejects inconsistent pagination instead of mixing snapshots', async () => {
  let count = 0;
  const request = async () => ({ items: [], next_offset: ++count === 1 ? 1 : null,
    snapshot_id: count === 1 ? 'old' : 'new' });
  await expect(loadGeographies(request)).rejects.toThrow(/snapshot/i);
});

test('surfaces structured server errors', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 503,
    json: async () => ({ error: { code: 'storage_unavailable', message: 'Data unavailable' } }) }));
  try { await expect(requestApi('/api/v1/geographies')).rejects.toThrow('Data unavailable'); }
  finally { vi.unstubAllGlobals(); }
});

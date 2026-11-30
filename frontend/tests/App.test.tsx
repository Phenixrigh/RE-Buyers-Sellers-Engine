import { render, screen, fireEvent } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import App, { MetricCard } from '../src/App';
import type { Market, Profile, Request } from '../src/services/api';

// A null-to-zero regression must change what a researcher sees.
test('distinguishes unavailable values from actual zeroes and exposes uncertainty', () => {
  render(<><MetricCard label="Households" value={0} unit="households" moe={0}/>
    <MetricCard label="Housing units" value={null} unit="housing_units" moe={null}/></>);
  expect(screen.getByText('0')).toBeInTheDocument();
  expect(screen.getByText('Unavailable')).toBeInTheDocument();
  expect(screen.getByText(/±0/)).toBeInTheDocument();
});

test('empty database guides ingestion without fabricated market cards', async () => {
  const load = async () => ({ items: [], total: 0 });
  render(<App request={load}/>);
  expect(await screen.findByText(/No market data loaded/)).toBeInTheDocument();
  expect(screen.queryByText('Example Coast County')).not.toBeInTheDocument();
});

test('failed API is visible and can be retried', async () => {
  const request = vi.fn().mockRejectedValueOnce(new Error('Service unavailable'))
    .mockResolvedValue({ items: [], total: 0 });
  render(<App request={request}/>);
  expect(await screen.findByRole('alert')).toHaveTextContent('Service unavailable');
  fireEvent.click(screen.getByRole('button', { name: 'Retry' }));
  expect(await screen.findByText(/No market data loaded/)).toBeInTheDocument();
});

test('pins profiles, comparisons and export to the listed snapshot after refresh', async () => {
  const old = 'a'.repeat(64), newer = 'b'.repeat(64);
  const market: Market = { id: 'county:06037', name: 'Example Coast', year: 2023, synthetic: true, geography: { id: '06037', type: 'county', vintage: 'unverified' } };
  const request: Request = async (path: string) => {
    if (path.startsWith('/api/v1/geographies')) return { items: [market], snapshot_id: old };
    const pinned = new URL(path, 'http://local').searchParams.get('snapshot_id') === old;
    const profile: Profile = { market_id: market.id, name: market.name, snapshot_id: pinned ? old : newer,
      synthetic: true, coverage: 'synthetic', observations: [{ metric_code: 'population',
        geography: market.geography, name: market.name, observation_type: 'survey', retrieved_at: '2026-11-30T00:00:00Z', synthetic: true, value: pinned ? 1000 : 9999, unit: 'persons', margin_of_error: 50,
        period_start: '2019-01-01', period_end: '2023-12-31', quality_flags: [],
        source_id: 'census_acs5', release_id: 'acs5-2023', published_at: null }] };
    return path.includes('/compare?') ? { markets: [profile] } : profile;
  };
  render(<App request={request}/>);
  expect(await screen.findByText('1,000', { selector: '.metric strong' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: /Export CSV/ })).toHaveAttribute('href', expect.stringContaining(`snapshot_id=${old}`));
  expect(await screen.findByText('1,000', { selector: 'td' })).toBeInTheDocument();
});

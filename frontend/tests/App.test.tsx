import { render, screen, fireEvent } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import App, { MetricCard } from '../src/App';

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

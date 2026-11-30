import { fireEvent, render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import { JobsPanel } from '../src/components/JobsPanel';
import type { JobPage } from '../src/services/api';

test('shows durable status, progress and error code without fake success', async () => {
  const request = async (): Promise<JobPage> => ({ items: [{ id: 'job-1', kind: 'verify_snapshot',
    snapshot_id: 'a'.repeat(64), status: 'failed', progress: 10, cancel_requested: false,
    created_at: '2026-11-30T00:00:00Z', started_at: null, finished_at: null,
    result_snapshot_id: null, error_code: 'verification_failed', retry_of: null }],
    total: 1, limit: 20, offset: 0, next_offset: null });
  render(<JobsPanel request={request}/>);
  expect(await screen.findByText('failed')).toBeInTheDocument();
  expect(screen.getByText('verification_failed')).toBeInTheDocument();
  expect(screen.queryByText('succeeded')).not.toBeInTheDocument();
});

test('refresh can recover failed job history request', async () => {
  let failed = true;
  const request = async (): Promise<JobPage> => {
    if (failed) throw new Error('Jobs unavailable');
    return { items: [], total: 0, limit: 20, offset: 0, next_offset: null };
  };
  render(<JobsPanel request={request}/>);
  expect(await screen.findByText('Jobs unavailable')).toBeInTheDocument();
  failed = false;
  fireEvent.click(screen.getByRole('button', { name: 'Refresh jobs' }));
  expect(await screen.findByText(/No verification jobs/)).toBeInTheDocument();
});

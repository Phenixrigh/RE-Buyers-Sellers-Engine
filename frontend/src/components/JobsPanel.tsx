import { useEffect, useState } from 'react';
import { getJobs, type JobPage } from '../services/api';

export function JobsPanel({ request = getJobs }: { request?: () => Promise<JobPage> }) {
  const [page, setPage] = useState<JobPage | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [refresh, setRefresh] = useState(0);
  useEffect(() => {
    let active = true;
    setLoading(true); setError('');
    request().then(data => { if (active) setPage(data); })
      .catch(err => { if (active) setError(err instanceof Error ? err.message : 'Job history unavailable'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [request, refresh]);
  return <section id="jobs" className="panel">
    <div className="section-title"><div><p className="eyebrow">LOCAL OPERATIONS</p><h2>Job activity</h2></div>
      <button onClick={() => setRefresh(n => n + 1)} disabled={loading}>Refresh jobs</button></div>
    <p>Verification jobs check stored snapshot integrity. They do not validate source accuracy.</p>
    {loading && <p role="status">Loading job history…</p>}
    {error && <p role="status">{error}</p>}
    {!loading && !error && page && (page.items.length ? <div className="table-scroll"><table>
      <caption className="sr-only">Recent local verification jobs</caption>
      <thead><tr><th scope="col">Job</th><th scope="col">Status</th><th scope="col">Progress</th><th scope="col">Result</th></tr></thead>
      <tbody>{page.items.map(job => <tr key={job.id}><th scope="row"><code title={job.id}>{job.id.slice(0, 8)}</code><br/>{job.kind.replaceAll('_', ' ')}</th>
        <td>{job.status}{job.cancel_requested && job.status === 'running' ? ' (cancellation requested)' : ''}</td>
        <td><progress aria-label={`Progress for job ${job.id}`} max={100} value={job.progress}/><br/>{job.progress}%</td>
        <td>{job.error_code || (job.result_snapshot_id ? 'Snapshot integrity verified' : '—')}</td></tr>)}</tbody>
    </table><p>Showing {page.items.length} of {page.total} jobs. Use the local CLI for queue controls.</p></div>
      : <p>No verification jobs yet. Queue a snapshot check using the documented local command.</p>)}
  </section>;
}

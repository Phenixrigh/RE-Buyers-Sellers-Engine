import { useEffect, useState } from 'react';

import { loadGeographies, requestApi, type Market, type Profile, type Request } from './services/api';
import { MetricCard } from './components/MetricCard';
import { Comparison } from './components/Comparison';
import { Provenance } from './components/Provenance';
import { JobsPanel } from './components/JobsPanel';
export { MetricCard } from './components/MetricCard';
const labels: Record<string, string> = { population: 'Population', households: 'Households', housing_units: 'Housing units' };

export default function App({ request = requestApi }: { request?: Request }) {
  const [markets, setMarkets] = useState<Market[]>([]);
  const [selected, setSelected] = useState('');
  const [snapshot, setSnapshot] = useState('');
  const [profile, setProfile] = useState<Profile | null>(null);
  const [compared, setCompared] = useState<Profile[]>([]);
  const [selection, setSelection] = useState<string[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    let active = true;
    setLoading(true); setError('');
    loadGeographies(request).then(data => {
      if (!active) return;
      const items = data.items || [];
      setSnapshot(data.snapshot_id || ''); setMarkets(items); setSelected(items[0]?.id || '');
      setSelection(items.slice(0, 3).map(m => m.id));
    }).catch(err => { if (active) setError(String(err.message)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [request, retry]);

  useEffect(() => {
    let active = true;
    setProfile(null);
    if (selected && snapshot) request(`/api/v1/markets/${encodeURIComponent(selected)}/profile?snapshot_id=${snapshot}`).then(data => {
      if (active) setProfile(data as Profile);
    }).catch(err => { if (active) setError(String(err.message)); });
    return () => { active = false; };
  }, [selected, snapshot, request, retry]);

  useEffect(() => {
    let active = true;
    setCompared([]);
    if (selection.length && snapshot) {
      const params = new URLSearchParams({ snapshot_id: snapshot }); selection.forEach(id => params.append('ids', id));
      request(`/api/v1/markets/compare?${params}`).then(data => {
        if (active) setCompared(data.markets || []);
      }).catch(err => { if (active) setError(String(err.message)); });
    }
    return () => { active = false; };
  }, [selection, snapshot, request]);

  return <div className="shell">
    <aside><a className="brand" href="#overview"><span className="brand-mark">F</span> Fieldnote</a><p className="aside-caption">DEMOGRAPHIC INTELLIGENCE</p>
      <nav aria-label="Main navigation"><a href="#overview">01 <span>Market overview</span></a><a href="#comparison">02 <span>Compare markets</span></a><a href="#jobs">03 <span>Job activity</span></a><a href="#sources">04 <span>Data & methodology</span></a></nav>
      <div className="aside-footer"><span className="status-dot"/> Local research workspace<p>Foundation preview · v0.1<br/>Public data. Clear provenance.</p></div>
    </aside>
    <main id="overview"><header><span>RESEARCH WORKSPACE / OVERVIEW</span><span className="badge">WORK IN PROGRESS</span></header>
      <section className="intro"><p className="eyebrow">UNDERSTAND THE PEOPLE BEHIND THE MARKET</p><h1>A clearer view of<br/>housing demand.</h1><p className="subtitle">Explore household and housing patterns, with the source and uncertainty always in view.</p></section>
      {(profile?.synthetic || markets.some(m => m.synthetic)) && <div className="notice" role="status"><b>Synthetic demonstration data.</b> These example values are for testing the application. They are not estimates for the named geographic identifiers.</div>}
      {error && <div className="notice error" role="alert">{error} <button onClick={() => setRetry(r => r + 1)}>Retry</button></div>}
      {loading ? <p role="status">Loading markets…</p> : !markets.length && !error ? <section className="panel empty"><h2>No market data loaded</h2><p>Run the ingestion command in the project README to load public data, or explicitly select the synthetic demo.</p><code>.venv/bin/python -m scripts.ingest --demo</code><p><button onClick={() => setRetry(r => r + 1)}>Reload data</button></p></section> : null}
      {markets.length > 0 && <>
        <section className="toolbar"><div><label htmlFor="market">Research market</label><select id="market" value={selected} onChange={e => { setError(''); setSelected(e.target.value); }}>{markets.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}</select></div><div className="period"><span>DATA SERIES</span><b>ACS five-year estimates</b></div>{profile && <a className="button" href={`/api/v1/markets/${encodeURIComponent(selected)}/export.csv?snapshot_id=${profile.snapshot_id}`}>Export CSV ↗</a>}</section>
        {profile ? <><div className="section-title"><h2>Market snapshot</h2><span>{profile.observations[0]?.period_start.slice(0, 4)}–{profile.observations[0]?.period_end.slice(0, 4)} survey window</span></div><section className="metrics">{profile.observations.map(o => <MetricCard key={o.metric_code} label={labels[o.metric_code] || o.metric_code} value={o.value} unit={o.unit} moe={o.margin_of_error ?? null}/>)}</section></> : <p role="status">Loading profile…</p>}
        <Comparison markets={markets} compared={compared} selection={selection} onSelectionChange={setSelection}/>

      </>}
      <JobsPanel/>
      <Provenance profile={profile}/>

      <footer>Aggregate research only. <span>Buyer activity, migration, maps and forecasts are planned; not available in this preview.</span></footer>
    </main>
  </div>;
}

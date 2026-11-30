import { useEffect, useState } from 'react';

type Market = { id: string; name: string; year: number; synthetic: boolean };
type Observation = { metric_code: string; value: number | null; unit: string; margin_of_error: number | null; period_start: string; period_end: string; quality_flags: string[]; source_id: string; release_id: string; published_at: string | null };
type Profile = { market_id: string; name: string; observations: Observation[]; snapshot_id: string; synthetic: boolean; coverage: string };
type ApiData = { items?: Market[]; markets?: Profile[] } & Partial<Profile>;
type Request = (path: string) => Promise<ApiData>;
const requestApi: Request = async (path) => {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Unable to load data (${response.status}). Check the local API.`);
  return response.json();
};
const number = (value: number) => value.toLocaleString('en-US', { maximumFractionDigits: 1 });
const labels: Record<string, string> = { population: 'Population', households: 'Households', housing_units: 'Housing units' };

export function MetricCard({ label, value, unit, moe }: { label: string; value: number | null; unit: string; moe: number | null }) {
  return <article className="metric"><h3>{label}</h3><strong>{value === null ? 'Unavailable' : number(value)}</strong><p>{unit.replaceAll('_', ' ')}</p><small>{moe === null ? 'Margin of error unavailable' : `±${number(moe)} margin of error`}</small></article>;
}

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
    request('/api/v1/geographies?limit=500').then(data => {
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
      <nav aria-label="Main navigation"><a href="#overview">01 <span>Market overview</span></a><a href="#comparison">02 <span>Compare markets</span></a><a href="#sources">03 <span>Data & methodology</span></a></nav>
      <div className="aside-footer"><span className="status-dot"/> Local research workspace<p>Foundation preview · v0.1<br/>Public data. Clear provenance.</p></div>
    </aside>
    <main id="overview"><header><span>RESEARCH WORKSPACE / OVERVIEW</span><span className="badge">WORK IN PROGRESS</span></header>
      <section className="intro"><p className="eyebrow">UNDERSTAND THE PEOPLE BEHIND THE MARKET</p><h1>A clearer view of<br/>housing demand.</h1><p className="subtitle">Explore household and housing patterns, with the source and uncertainty always in view.</p></section>
      {(profile?.synthetic || markets.some(m => m.synthetic)) && <div className="notice" role="status"><b>Synthetic demonstration data.</b> These example values are for testing the application. They are not estimates for the named geographic identifiers.</div>}
      {error && <div className="notice error" role="alert">{error} <button onClick={() => setRetry(r => r + 1)}>Retry</button></div>}
      {loading ? <p role="status">Loading markets…</p> : !markets.length && !error ? <section className="panel empty"><h2>No market data loaded</h2><p>Run the ingestion command in the project README to load public data, or explicitly select the synthetic demo.</p><code>.venv/bin/python -m scripts.ingest --demo</code><p><button onClick={() => setRetry(r => r + 1)}>Reload data</button></p></section> : null}
      {markets.length > 0 && <>
        <section className="toolbar"><div><label htmlFor="market">Research market</label><select id="market" value={selected} onChange={e => { setError(''); setSelected(e.target.value); }}>{markets.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}</select></div><div className="period"><span>DATA SERIES</span><b>ACS five-year estimates</b></div>{profile && <a className="button" href={`/api/v1/markets/${encodeURIComponent(selected)}/export.csv?snapshot_id=${profile.snapshot_id}`}>Export CSV ↗</a>}</section>
        {profile ? <><div className="section-title"><h2>Market snapshot</h2><span>{profile.observations[0]?.period_start.slice(0, 4)}–{profile.observations[0]?.period_end.slice(0, 4)} survey window</span></div><section className="metrics">{profile.observations.map(o => <MetricCard key={o.metric_code} label={labels[o.metric_code] || o.metric_code} value={o.value} unit={o.unit} moe={o.margin_of_error}/>)}</section></> : <p role="status">Loading profile…</p>}
        <section id="comparison" className="panel"><div className="section-title"><div><p className="eyebrow">SIDE BY SIDE</p><h2>Compare markets</h2></div><span>Up to 3 markets · same snapshot</span></div><fieldset><legend>Markets to compare</legend>{markets.map(m => <label className="check" key={m.id}><input type="checkbox" checked={selection.includes(m.id)} disabled={!selection.includes(m.id) && selection.length >= 3} onChange={() => setSelection(ids => ids.includes(m.id) ? ids.filter(id => id !== m.id) : [...ids, m.id])}/>{m.name}</label>)}</fieldset><div className="table-scroll"><table><caption className="sr-only">County survey estimate comparison</caption><thead><tr><th scope="col">Market</th><th scope="col">Population</th><th scope="col">Households</th><th scope="col">Housing units</th></tr></thead><tbody>{compared.map(p => <tr key={p.market_id}><th scope="row">{p.name}</th>{['population', 'households', 'housing_units'].map(code => { const o = p.observations.find(o => o.metric_code === code); return <td key={code}>{o?.value == null ? 'Unavailable' : number(o.value)}</td>; })}</tr>)}</tbody></table></div></section>
      </>}
      <section id="sources" className="panel methods"><div><p className="eyebrow">KNOW WHAT YOU ARE READING</p><h2>Sources & limitations</h2><p>ACS estimates describe populations and households. They do not identify buyers, sellers, individual intent, or housing transactions.</p></div><dl><dt>Coverage</dt><dd>{profile?.coverage || 'County-level ACS five-year format; live source verification pending.'}</dd><dt>Release</dt><dd>{profile?.observations[0]?.release_id || 'No active release'}</dd><dt>Publication date</dt><dd>Unverified — excluded from historical as-of analysis.</dd><dt>Quality</dt><dd>Unavailable values are never replaced with zero. Multi-year windows can overlap; margins of error require care when comparing estimates.</dd><dt>Snapshot</dt><dd className="hash">{profile?.snapshot_id || 'None loaded'}</dd></dl></section>
      <footer>Aggregate research only. <span>Buyer activity, migration, maps and forecasts are planned; not available in this preview.</span></footer>
    </main>
  </div>;
}

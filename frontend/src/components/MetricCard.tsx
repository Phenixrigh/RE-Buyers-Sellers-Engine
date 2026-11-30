export const formatNumber = (value: number) => value.toLocaleString('en-US', { maximumFractionDigits: 1 });
export function MetricCard({ label, value, unit, moe }: { label: string; value: number | null; unit: string; moe: number | null }) {
  return <article className="metric">
    <h3>{label}</h3><strong>{value === null ? 'Unavailable' : formatNumber(value)}</strong>
    <p>{unit.replaceAll('_', ' ')}</p>
    <small>{moe === null ? 'Margin of error unavailable' : `±${formatNumber(moe)} margin of error`}</small>
  </article>;
}

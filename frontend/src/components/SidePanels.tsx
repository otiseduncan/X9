export function SidePanels({ snapshots }: { snapshots: Array<Record<string, unknown>> }) {
  const [health, models, brain, continuity, github, selfBuild] = snapshots;
  return (
    <aside className="side-grid">
      <Panel title="Brain/Memory" data={brain} />
      <Panel title="Continuity" data={continuity} />
      <Panel title="Tools/System" data={{ health, models }} />
      <Panel title="GitHub" data={github} />
      <Panel title="Self-build" data={selfBuild} />
      <Panel title="Diagnostics" data={{ voice: 'shared chat route', approvals: 'point-click required' }} />
    </aside>
  );
}

function Panel({ title, data }: { title: string; data?: Record<string, unknown> }) {
  return (
    <section className="panel">
      <div className="panel-heading"><span>{title}</span></div>
      <pre>{JSON.stringify(data || {}, null, 2)}</pre>
    </section>
  );
}

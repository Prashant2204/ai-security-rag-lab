export default function App() {
  const title = import.meta.env.VITE_APP_TITLE || 'AI Security & Trust Platform';

  return (
    <main className="min-h-screen bg-slate-950 px-6 py-20 text-slate-100">
      <div className="mx-auto max-w-3xl">
        <p className="text-sm font-semibold uppercase tracking-widest text-teal-300">
          Developer security advisor
        </p>
        <h1 className="mt-4 text-4xl font-bold tracking-tight sm:text-5xl">{title}</h1>
        <p className="mt-6 text-lg leading-8 text-slate-300">
          Practical, evidence-based guidance for building secure AI applications,
          RAG systems, agents and MCP integrations.
        </p>
        <p className="mt-8 rounded-xl border border-slate-700 bg-slate-900 p-5 text-slate-300">
          The platform is under development. Security advice and chat are not yet available.
        </p>
      </div>
    </main>
  );
}

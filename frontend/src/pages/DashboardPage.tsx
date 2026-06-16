import { type FormEvent, type ReactNode, useEffect, useState } from 'react'
import { Activity, ArrowRight, LoaderCircle, ShieldCheck, Sparkles, Trophy, TrendingUp } from 'lucide-react'

import { fetchHealth, type MatchPredictionRequest } from '../api/client'
import { predictions$, requestPrediction, type PredictionState } from '../state/matches.store'

const defaultRequest: MatchPredictionRequest = {
  home_team: 'Brazil',
  away_team: 'Argentina',
  league: 'World Cup',
  season: '2026',
  date: '2026-06-01',
  home_odds: 2.05,
  draw_odds: 3.2,
  away_odds: 3.6,
}

function ProbabilityBar({ label, value, accent }: { label: string; value: number; accent: string }) {
  const percent = `${Math.round(value * 100)}%`

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-sm text-slate-200">
        <span>{label}</span>
        <span>{percent}</span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-slate-800/80">
        <div className={`h-full rounded-full ${accent}`} style={{ width: percent }} />
      </div>
    </div>
  )
}

export function DashboardPage() {
  const [formState, setFormState] = useState(defaultRequest)
  const [predictionState, setPredictionState] = useState<PredictionState>({ status: 'idle' })
  const [healthStatus, setHealthStatus] = useState<string>('Checking backend...')

  useEffect(() => {
    const subscription = predictions$.subscribe(setPredictionState)
    void fetchHealth()
      .then((response) => setHealthStatus(response.status))
      .catch(() => setHealthStatus('Backend unavailable'))

    return () => subscription.unsubscribe()
  }, [])

  function updateField<K extends keyof MatchPredictionRequest>(field: K, value: MatchPredictionRequest[K]) {
    setFormState((current) => ({ ...current, [field]: value }))
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    await requestPrediction(formState)
  }

  const response = predictionState.response

  return (
    <main className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(15,23,42,0.95),_rgba(2,6,23,1))] text-slate-50">
      <div className="mx-auto flex min-h-screen w-full max-w-7xl flex-col gap-8 px-4 py-8 sm:px-6 lg:px-8">
        <header className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-2xl space-y-4">
              <div className="inline-flex items-center gap-2 rounded-full border border-emerald-400/30 bg-emerald-400/10 px-3 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-emerald-300">
                <Sparkles className="h-3.5 w-3.5" />
                Football Prediction Platform
              </div>
              <div className="space-y-3">
                <h1 className="text-4xl font-black tracking-tight text-white sm:text-5xl">Predict match outcomes with a compact model dashboard.</h1>
                <p className="max-w-2xl text-sm leading-6 text-slate-300 sm:text-base">
                  Enter upcoming match details, run the backend model, and inspect probability edges in one place.
                </p>
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-3 lg:w-[24rem]">
              <InfoCard icon={<ShieldCheck className="h-5 w-5" />} label="Backend" value={healthStatus} />
              <InfoCard icon={<TrendingUp className="h-5 w-5" />} label="Model" value={response?.model_version ?? 'Not run'} />
              <InfoCard icon={<Activity className="h-5 w-5" />} label="Status" value={predictionState.status} />
            </div>
          </div>
        </header>

        <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <section className="rounded-3xl border border-white/10 bg-slate-950/70 p-6 shadow-xl shadow-slate-950/30 backdrop-blur-xl">
            <div className="mb-6 flex items-center gap-3">
              <div className="rounded-2xl bg-cyan-400/10 p-3 text-cyan-300">
                <Trophy className="h-6 w-6" />
              </div>
              <div>
                <h2 className="text-xl font-semibold text-white">Prediction form</h2>
                <p className="text-sm text-slate-400">Fields map directly to the backend `/predict` endpoint.</p>
              </div>
            </div>

            <form className="grid gap-4 md:grid-cols-2" onSubmit={handleSubmit}>
              <Field label="Home team" value={formState.home_team} onChange={(value) => updateField('home_team', value)} />
              <Field label="Away team" value={formState.away_team} onChange={(value) => updateField('away_team', value)} />
              <Field label="League" value={formState.league} onChange={(value) => updateField('league', value)} />
              <Field label="Season" value={formState.season} onChange={(value) => updateField('season', value)} />
              <Field label="Match date" type="date" value={formState.date} onChange={(value) => updateField('date', value)} />
              <div className="grid grid-cols-3 gap-3">
                <Field label="Home odds" type="number" step="0.01" value={String(formState.home_odds ?? '')} onChange={(value) => updateField('home_odds', parseOptionalNumber(value))} />
                <Field label="Draw odds" type="number" step="0.01" value={String(formState.draw_odds ?? '')} onChange={(value) => updateField('draw_odds', parseOptionalNumber(value))} />
                <Field label="Away odds" type="number" step="0.01" value={String(formState.away_odds ?? '')} onChange={(value) => updateField('away_odds', parseOptionalNumber(value))} />
              </div>

              <button
                type="submit"
                className="mt-2 inline-flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-cyan-500 via-sky-500 to-indigo-500 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-cyan-500/20 transition hover:brightness-110 md:col-span-2"
              >
                <ArrowRight className="h-4 w-4" />
                Predict match
              </button>
            </form>
          </section>

          <section className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-xl shadow-slate-950/30 backdrop-blur-xl">
            <div className="mb-6 flex items-center gap-3">
              <div className="rounded-2xl bg-emerald-400/10 p-3 text-emerald-300">
                <LoaderCircle className={`h-6 w-6 ${predictionState.status === 'loading' ? 'animate-spin' : ''}`} />
              </div>
              <div>
                <h2 className="text-xl font-semibold text-white">Model output</h2>
                <p className="text-sm text-slate-400">Probabilities returned by the backend model.</p>
              </div>
            </div>

            {response ? (
              <div className="space-y-5">
                <ProbabilityBar label="Home win" value={response.home_win_prob} accent="bg-cyan-400" />
                <ProbabilityBar label="Draw" value={response.draw_prob} accent="bg-amber-300" />
                <ProbabilityBar label="Away win" value={response.away_win_prob} accent="bg-rose-400" />

                <div className="rounded-2xl border border-white/10 bg-slate-950/70 p-4 text-sm text-slate-300">
                  <p className="font-semibold text-white">Model version</p>
                  <p>{response.model_version}</p>
                </div>
              </div>
            ) : (
              <div className="flex h-full min-h-[18rem] flex-col items-center justify-center rounded-2xl border border-dashed border-white/10 bg-slate-950/50 px-6 text-center text-sm text-slate-400">
                <Sparkles className="mb-3 h-10 w-10 text-cyan-300" />
                Run a prediction to see probabilities, model version, and output state here.
              </div>
            )}
          </section>
        </div>
      </div>
    </main>
  )
}

function Field({
  label,
  value,
  onChange,
  type = 'text',
  step,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  type?: string
  step?: string
}) {
  return (
    <label className="space-y-2 text-sm text-slate-300">
      <span className="block font-medium text-slate-200">{label}</span>
      <input
        type={type}
        step={step}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="w-full rounded-2xl border border-white/10 bg-slate-950/80 px-4 py-3 text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/20"
      />
    </label>
  )
}

function InfoCard({ icon, label, value }: { icon: ReactNode; label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-slate-950/60 p-4 shadow-lg shadow-slate-950/20 flex-1">
      <div className="mb-3 flex h-10 w-10 items-center justify-center rounded-2xl bg-white/5 text-cyan-300">{icon}</div>
      <p className="text-xs uppercase tracking-[0.2em] text-slate-500">{label}</p>
      <p className="mt-1 text-sm font-semibold text-white">{value}</p>
    </div>
  )
}

function parseOptionalNumber(value: string): number | null {
  if (!value.trim()) {
    return null
  }

  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : null
}

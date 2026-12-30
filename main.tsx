import { Scope } from './Scope'
import React, { useEffect, useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'

type Status = 'Confirmed' | 'Unclear' | 'Missing'
type Polarity = 'included' | 'excluded' | 'conditional' | 'neutral'
type PriorityLabel = 'Critical' | 'High' | 'Medium' | 'Low'

type Item = {
  id: string
  category: string
  claim: string
  status: Status
  quote: string | null
  start: number | null
  end: number | null
  polarity: Polarity
  dependencies: string[]
  decision: string | null
  priority: number
  priority_label: PriorityLabel
  reason: string
  question: string
  origin: string
}

type ReviewSummary = {
  confirmed: number
  unclear: number
  missing: number
  conflicts: number
}

type Review = {
  items: Item[]
  original: string
  mode: string
  duration_ms: number
  summary: ReviewSummary
  scope_preview: 'turf' | 'checkout' | null
}

type HumanOverride = {
  status?: Status
  polarity?: Polarity
  decision?: string
  claim?: string
}

type HealthState = {
  ok: boolean
  reachable: boolean
  model: string
  model_available: boolean
  detail: string
} | null

const EXAMPLES = [
  {
    label: 'Football turf',
    text: 'I run a football turf. I want people to book games online, even if they don’t have a full team. Keep it simple. We need it before the league starts.',
  },
  {
    label: 'E-commerce',
    text: 'I want an online clothing store with product categories, shopping cart and order tracking. We might add online payments later. My budget is ₹50,000.',
  },
  {
    label: 'Restaurant',
    text: 'I own a restaurant and want customers to reserve tables online. Customers should not be required to create accounts. We need it by March 15.',
  },
  {
    label: 'Portfolio',
    text: 'We need a portfolio website with five pages. Our maximum budget is ₹25,000. It must be completed by January 20, 2027. We will provide all images and text.',
  },
  {
    label: 'Appointment',
    text: 'I need a clinic appointment booking system where patients can book appointments and doctors can manage their availability. Maybe add video consultations later.',
  },
] as const

function originLabel(origin: string): string {
  if (origin === 'human') return 'Human decision'
  if (origin === 'system_rule') return 'System rule'
  if (origin === 'ai_inferred') return 'AI interpretation'
  return 'Client evidence'
}

function effectiveItem(item: Item, overrides: Record<string, HumanOverride>): Item {
  const ov = overrides[item.id]
  if (!ov) return item
  return {
    ...item,
    status: ov.status ?? item.status,
    polarity: ov.polarity ?? item.polarity,
    decision: ov.decision !== undefined ? ov.decision : item.decision,
    claim: ov.claim ?? item.claim,
    origin: 'human',
  }
}

function buildBrief(r: Review, items: Item[], checked: Record<string, boolean>): string {
  const confirmed = items.filter((i) => i.status === 'Confirmed' && i.polarity !== 'excluded')
  const exclusions = items.filter((i) => i.status === 'Confirmed' && i.polarity === 'excluded')
  const budgets = confirmed.filter((i) => i.category === 'Budget')
  const timelines = confirmed.filter((i) => i.category === 'Timeline')
  const responsibilities = confirmed.filter((i) => i.category === 'Content' || i.category === 'Responsibility')
  const deliverables = confirmed.filter(
    (i) => !['Budget', 'Timeline', 'Content', 'Responsibility'].includes(i.category)
  )
  const unresolved = items.filter((i) => i.status !== 'Confirmed')
  const conflicts = items.filter((i) => i.priority === 0)
  const questions = Array.from(
    new Set(
      [...items]
        .filter((i) => !(i.status === 'Confirmed' && i.decision))
        .sort((a, b) => a.priority - b.priority)
        .map((i) => i.question)
        .filter(Boolean)
    )
  ).slice(0, 5)

  const lines: string[] = [
    'PROJECT BRIEF',
    'Project title: Client Scope Brief',
    '',
    'CONFIRMED DELIVERABLES',
    ...(deliverables.length
      ? deliverables.map(
          (i) =>
            `[${checked[i.id] ? 'x' : ' '}] ${i.claim}${i.origin === 'human' ? ' [Human approved]' : ''}${
              i.decision ? ` (Decision: ${i.decision})` : ''
            }`
        )
      : ['To be confirmed']),
    '',
    'EXPLICIT EXCLUSIONS',
    ...(exclusions.length
      ? exclusions.map((i) => `• ${i.claim}${i.decision ? ` (${i.decision})` : ''}`)
      : ['None stated']),
    '',
    'BUDGET & TIMELINE',
    `Budget: ${budgets.length ? budgets.map((b) => b.claim).join('; ') : 'To be confirmed'}`,
    `Timeline: ${timelines.length ? timelines.map((t) => t.claim).join('; ') : 'To be confirmed'}`,
    `Responsibilities: ${responsibilities.length ? responsibilities.map((x) => x.claim).join('; ') : 'To be confirmed'}`,
    '',
    'TO BE CONFIRMED',
    ...(unresolved.length
      ? unresolved.map((i) => `• ${i.claim}${i.decision ? ` — Note: ${i.decision}` : ''}`)
      : ['None']),
  ]

  if (conflicts.length) {
    lines.push('', 'CONFLICTING REQUIREMENTS', ...conflicts.map((c) => `⚠ ${c.claim} (“${c.quote}”)`))
  }

  lines.push(
    '',
    'CLIENT QUESTIONS',
    ...(questions.length ? questions.map((q, n) => `${n + 1}. ${q}`) : ['No open questions']),
    '',
    'ORIGINAL REQUEST',
    `“${r.original}”`
  )
  return lines.join('\n')
}

function App() {
  const [input, setInput] = useState('')
  const [result, setResult] = useState<Review | null>(null)
  const [body, setBody] = useState('')
  const [dirty, setDirty] = useState(false)
  const [briefStale, setBriefStale] = useState(false)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [errorMsg, setErrorMsg] = useState('')
  const [filter, setFilter] = useState<'All' | Status>('All')
  const [highlightSpan, setHighlightSpan] = useState<[number, number] | null>(null)
  const [overrides, setOverrides] = useState<Record<string, HumanOverride>>({})
  const [checked, setChecked] = useState<Record<string, boolean>>({})
  const [collapsed, setCollapsed] = useState<Record<string, boolean>>({})
  const [editingId, setEditingId] = useState<string | null>(null)
  const [decisionInput, setDecisionInput] = useState('')
  const [decisionHint, setDecisionHint] = useState('')
  const [showAllQuestions, setShowAllQuestions] = useState(false)
  const [health, setHealth] = useState<HealthState>(null)

  useEffect(() => {
    fetch('/health')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.ollama) setHealth(d.ollama)
      })
      .catch(() => setHealth(null))
  }, [])

  const effectiveItems = useMemo(
    () => (result ? result.items.map((i) => effectiveItem(i, overrides)) : []),
    [result, overrides]
  )

  useEffect(() => {
    if (!result) return
    if (!dirty) {
      setBody(buildBrief(result, effectiveItems, checked))
      setBriefStale(false)
    } else {
      setBriefStale(true)
    }
  }, [result, effectiveItems, checked, dirty])

  async function run() {
    if (!/[A-Za-z0-9\u0900-\u097F]/.test(input)) {
      setErrorMsg('Please include words or numbers, not only punctuation.')
      return
    }
    if (result && dirty && !confirm('Replace your edited brief?')) return
    setBusy(true)
    setNotice('')
    setErrorMsg('')
    try {
      const res = await fetch('/api/review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: input }),
      })
      if (!res.ok) {
        const err = await res.json().catch(() => null)
        const msg = err?.detail?.[0]?.msg || err?.detail || 'Please enter a valid project request with words or numbers.'
        setErrorMsg(String(msg))
        return
      }
      const r: Review = await res.json()
      setResult(r)
      setOverrides({})
      setChecked({})
      setCollapsed({})
      setHighlightSpan(null)
      setEditingId(null)
      setDecisionHint('')
      setDirty(false)
      setBriefStale(false)
      setBody(buildBrief(r, r.items, {}))
      requestAnimationFrame(() => document.getElementById('review')?.scrollIntoView({ behavior: 'smooth' }))
    } catch {
      setErrorMsg('Review failed. Check that the local BriefReady server is running and retry.')
    } finally {
      setBusy(false)
    }
  }

  function handleConfirm(item: Item) {
    // Missing items require a meaningful human decision before being confirmed
    if (item.status === 'Missing' && !item.decision?.trim()) {
      setEditingId(item.id)
      setDecisionInput('')
      setDecisionHint('Add a client decision note before confirming a missing decision.')
      setCollapsed((c) => ({ ...c, [item.id]: false }))
      return
    }
    // Preserve existing polarity (never turn an exclusion into an included deliverable)
    setOverrides((o) => ({
      ...o,
      [item.id]: { ...o[item.id], status: 'Confirmed', polarity: item.polarity },
    }))
    setDecisionHint('')
  }

  async function copyText(questionsOnly = false) {
    const value = questionsOnly
      ? body.match(/(?:^|\n)CLIENT QUESTIONS\n([\s\S]*?)\n\nORIGINAL REQUEST\n/)?.[1]?.trim()
      : body
    if (!value) {
      setNotice('No questions found. Select the edited section manually.')
      return
    }
    try {
      await navigator.clipboard.writeText(value)
      setNotice(questionsOnly ? 'Questions copied' : 'Draft copied')
    } catch {
      const field = document.getElementById('draft') as HTMLTextAreaElement
      field?.focus()
      const start = body.indexOf(value)
      if (start >= 0) field?.setSelectionRange(start, start + value.length)
      setNotice('Text selected. Use Ctrl+C / Cmd+C to copy.')
    }
  }

  function downloadBrief(ext: 'md' | 'txt') {
    const blob = new Blob([body], { type: ext === 'md' ? 'text/markdown;charset=utf-8' : 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `briefready-scope.${ext}`
    a.click()
    URL.revokeObjectURL(url)
    setNotice(`Downloaded briefready-scope.${ext}`)
  }

  // Convert Python Unicode code-point offsets safely using Array.from(text)
  function renderOriginalWithHighlight(text: string) {
    if (!highlightSpan) return text
    const chars = Array.from(text)
    const [s, e] = highlightSpan
    if (s < 0 || e > chars.length || s >= e) return text
    return (
      <>
        {chars.slice(0, s).join('')}
        <mark>{chars.slice(s, e).join('')}</mark>
        {chars.slice(e).join('')}
      </>
    )
  }

  const allQuestions = useMemo(() => {
    return Array.from(
      new Set(
        [...effectiveItems]
          .filter((i) => !(i.status === 'Confirmed' && i.decision))
          .sort((a, b) => a.priority - b.priority)
          .map((i) => i.question)
          .filter(Boolean)
      )
    )
  }, [effectiveItems])

  const visibleItems = effectiveItems.filter((i) => filter === 'All' || i.status === filter)
  const counts = {
    Confirmed: effectiveItems.filter((i) => i.status === 'Confirmed').length,
    Unclear: effectiveItems.filter((i) => i.status === 'Unclear').length,
    Missing: effectiveItems.filter((i) => i.status === 'Missing').length,
    Conflicts: effectiveItems.filter((i) => i.priority === 0).length,
  }

  const deliverablesForChecklist = effectiveItems.filter(
    (i) => i.status === 'Confirmed' && i.polarity !== 'excluded' && !['Budget', 'Timeline', 'Content', 'Responsibility'].includes(i.category)
  )

  return (
    <>
      <header>
        <b>
          <span>✓</span> BriefReady
        </b>
        <div className="ai-status">
          <small>
            {health
              ? health.ok
                ? `Local AI ready · ${health.model}`
                : `Fallback ready · ${health.detail}`
              : 'Local workspace'}
          </small>
        </div>
      </header>

      <main>
        <section className="intro">
          <small>01 / CLIENT INPUT</small>
          <h1>From request to brief.</h1>
          <p>Separate confirmed scope, unclear wording, and missing decisions with verbatim evidence.</p>
          <article>
            <div>
              <label htmlFor="input">Client request</label>
              <div className="btn-row">
                {EXAMPLES.map((ex) => (
                  <button
                    key={ex.label}
                    type="button"
                    className="link example-btn"
                    disabled={busy}
                    onClick={() => {
                      setInput(ex.text)
                      setErrorMsg('')
                    }}
                  >
                    {ex.label === 'Football turf' ? 'Try turf example ↗' : ex.label}
                  </button>
                ))}
                {input && (
                  <button
                    type="button"
                    className="link"
                    disabled={busy}
                    onClick={() => {
                      setInput('')
                      setErrorMsg('')
                    }}
                  >
                    Clear
                  </button>
                )}
              </div>
            </div>
            <textarea
              id="input"
              disabled={busy}
              maxLength={4000}
              value={input}
              onChange={(e) => {
                setInput(e.target.value)
                setErrorMsg('')
              }}
              placeholder="Paste a WhatsApp message, email, or project idea here…"
            />
            {errorMsg && (
              <p className="error-banner" role="alert">
                {errorMsg}
              </p>
            )}
            <div>
              <small>{input.length} / 4000</small>
              <button type="button" disabled={!input.trim() || busy} onClick={run}>
                {busy ? 'Analyzing with Ollama…' : 'Review request →'}
              </button>
            </div>
          </article>
        </section>

        {result && (
          <section id="review">
            <div className="review-head">
              <div>
                <small>
                  02 / {result.mode} · {(result.duration_ms / 1000).toFixed(2)}s
                </small>
                <h2>Scope review</h2>
              </div>
              <div className="summary-pills" aria-label="Review counts">
                <span className="pill Confirmed">Confirmed · {counts.Confirmed}</span>
                <span className="pill Unclear">Unclear · {counts.Unclear}</span>
                <span className="pill Missing">Missing · {counts.Missing}</span>
                {counts.Conflicts > 0 && <span className="pill Conflict">Conflicts · {counts.Conflicts}</span>}
              </div>
            </div>

            <nav className="mobile-jump" aria-label="Section quick navigation">
              <a href="#evidence-list">Requirements</a>
              {result.scope_preview && <a href="#scope-preview">Scope preview</a>}
              <a href="#questions-card">Questions</a>
              <a href="#brief-panel">Editable brief</a>
            </nav>

            {result.mode.startsWith('Rule-based fallback') && (
              <div className="fallback-banner" role="status">
                <span>Running in deterministic fallback mode ({result.mode}).</span>
                <button type="button" className="secondary" onClick={run}>
                  Retry AI
                </button>
              </div>
            )}

            <blockquote aria-label="Original client request">{renderOriginalWithHighlight(result.original)}</blockquote>

            {result.scope_preview && <Scope key={result.original} kind={result.scope_preview} />}

            <aside>
              <section id="evidence-list">
                <nav className="filter-bar" aria-label="Filter requirements by status">
                  {(['All', 'Confirmed', 'Unclear', 'Missing'] as const).map((tab) => (
                    <button
                      key={tab}
                      type="button"
                      className="secondary"
                      aria-pressed={filter === tab}
                      onClick={() => setFilter(tab)}
                    >
                      {tab}
                    </button>
                  ))}
                </nav>

                {!visibleItems.length && (
                  <article>
                    <p>No items in this category.</p>
                  </article>
                )}

                {visibleItems.map((i) => {
                  const isConflict = i.priority === 0
                  const isCollapsed = !!collapsed[i.id]
                  return (
                    <article key={i.id} className={`req-card status-${i.status}${isConflict ? ' card-conflict' : ''}`}>
                      <div className="card-top">
                        <div className="btn-row">
                          <strong className={i.status}>{i.status}</strong>
                          <span className="origin-tag">{originLabel(i.origin)}</span>
                          {i.polarity === 'excluded' && <span className="polarity-tag">Excluded</span>}
                          {isConflict && <span className="conflict-tag">Conflict</span>}
                        </div>
                        <div className="btn-row">
                          <small>
                            {i.category} · {i.priority_label}
                          </small>
                          <button
                            type="button"
                            className="link collapse-btn"
                            aria-expanded={!isCollapsed}
                            onClick={() => setCollapsed((c) => ({ ...c, [i.id]: !c[i.id] }))}
                          >
                            {isCollapsed ? 'Expand' : 'Collapse'}
                          </button>
                        </div>
                      </div>

                      <p className="claim-title">{i.claim}</p>

                      {!isCollapsed && (
                        <>
                          {i.quote && (
                            <button
                              type="button"
                              className="quote-btn"
                              onClick={() => setHighlightSpan([i.start ?? 0, i.end ?? 0])}
                              title="Highlight quote in original request"
                            >
                              “{i.quote}” <small>[{i.start}..{i.end}]</small>
                            </button>
                          )}

                          {i.reason && <p className="meta-note">{i.reason}</p>}
                          {i.question && <p className="meta-question">Question: {i.question}</p>}
                          {i.dependencies.length > 0 && (
                            <p className="meta-note">Depends on: {i.dependencies.join(', ')}</p>
                          )}
                          {i.decision && <p className="human-decision">Human decision: {i.decision}</p>}

                          <div className="card-actions">
                            <button type="button" className="secondary" onClick={() => handleConfirm(i)}>
                              Confirm
                            </button>
                            <button
                              type="button"
                              className="secondary"
                              onClick={() =>
                                setOverrides((o) => ({
                                  ...o,
                                  [i.id]: { ...o[i.id], status: 'Confirmed', polarity: 'included' },
                                }))
                              }
                            >
                              Include
                            </button>
                            <button
                              type="button"
                              className="secondary"
                              onClick={() =>
                                setOverrides((o) => ({
                                  ...o,
                                  [i.id]: { ...o[i.id], status: 'Confirmed', polarity: 'excluded' },
                                }))
                              }
                            >
                              Exclude
                            </button>
                            <button
                              type="button"
                              className="secondary"
                              onClick={() =>
                                setOverrides((o) => ({ ...o, [i.id]: { ...o[i.id], status: 'Unclear' } }))
                              }
                            >
                              Flag unclear
                            </button>
                            <button
                              type="button"
                              className="secondary"
                              onClick={() => {
                                setEditingId(editingId === i.id ? null : i.id)
                                setDecisionInput(i.decision || '')
                                setDecisionHint('')
                              }}
                            >
                              {editingId === i.id ? 'Close note' : 'Add decision'}
                            </button>
                            {overrides[i.id] && (
                              <button
                                type="button"
                                className="link"
                                onClick={() =>
                                  setOverrides((o) => {
                                    const next = { ...o }
                                    delete next[i.id]
                                    return next
                                  })
                                }
                              >
                                Reset
                              </button>
                            )}
                          </div>

                          {editingId === i.id && (
                            <div className="decision-box">
                              {decisionHint && <p className="meta-question">{decisionHint}</p>}
                              <div className="btn-row" style={{ width: '100%' }}>
                                <input
                                  type="text"
                                  aria-label={`Decision note for ${i.claim}`}
                                  value={decisionInput}
                                  onChange={(e) => setDecisionInput(e.target.value)}
                                  placeholder="Record client decision or clarification..."
                                />
                                <button
                                  type="button"
                                  onClick={() => {
                                    const note = decisionInput.trim()
                                    if (!note) return
                                    setOverrides((o) => ({
                                      ...o,
                                      [i.id]: {
                                        ...o[i.id],
                                        decision: note,
                                        status: i.status === 'Missing' ? 'Confirmed' : o[i.id]?.status,
                                      },
                                    }))
                                    setEditingId(null)
                                    setDecisionHint('')
                                  }}
                                >
                                  Save
                                </button>
                              </div>
                            </div>
                          )}
                        </>
                      )}
                    </article>
                  )
                })}

                {allQuestions.length > 0 && (
                  <article id="questions-card">
                    <div className="card-top">
                      <strong>Prioritized Questions · {allQuestions.length}</strong>
                      <button type="button" className="link" onClick={() => copyText(true)}>
                        Copy questions
                      </button>
                    </div>
                    <ol className="q-list">
                      {(showAllQuestions ? allQuestions : allQuestions.slice(0, 5)).map((q) => (
                        <li key={q}>{q}</li>
                      ))}
                    </ol>
                    {allQuestions.length > 5 && (
                      <button type="button" className="link" onClick={() => setShowAllQuestions(!showAllQuestions)}>
                        {showAllQuestions ? 'Show top 5' : `Show all ${allQuestions.length} questions`}
                      </button>
                    )}
                  </article>
                )}
              </section>

              <article id="brief-panel" className="sticky-brief">
                <div>
                  <label htmlFor="draft">Editable brief</label>
                  <div className="btn-row">
                    <button type="button" className="secondary" onClick={() => downloadBrief('md')}>
                      .md
                    </button>
                    <button type="button" className="secondary" onClick={() => downloadBrief('txt')}>
                      .txt
                    </button>
                    <button type="button" onClick={() => copyText(false)}>
                      Copy brief
                    </button>
                  </div>
                </div>

                {dirty && briefStale && (
                  <div className="sync-banner" role="status">
                    <span>Cards or checklist updated while brief has manual edits.</span>
                    <button
                      type="button"
                      className="secondary"
                      onClick={() => {
                        if (confirm('Reconcile brief from updated cards? Manual edits to generated sections will be replaced.')) {
                          setDirty(false)
                          setBriefStale(false)
                          setBody(buildBrief(result, effectiveItems, checked))
                        }
                      }}
                    >
                      Reconcile brief
                    </button>
                  </div>
                )}

                {deliverablesForChecklist.length > 0 && (
                  <div className="checklist-interactive" aria-label="Interactive deliverables checklist">
                    {deliverablesForChecklist.map((d) => (
                      <label key={d.id} className="check-item">
                        <input
                          type="checkbox"
                          checked={!!checked[d.id]}
                          onChange={(e) => setChecked((c) => ({ ...c, [d.id]: e.target.checked }))}
                        />
                        <span>{d.claim}</span>
                      </label>
                    ))}
                  </div>
                )}

                <textarea
                  id="draft"
                  value={body}
                  onChange={(e) => {
                    setBody(e.target.value)
                    setDirty(true)
                    setNotice('')
                  }}
                />
                <div className="btn-row">
                  <button type="button" className="link" onClick={() => copyText(true)}>
                    Copy questions only
                  </button>
                  {dirty && (
                    <button
                      type="button"
                      className="link"
                      onClick={() => {
                        if (confirm('Reset manual edits and rebuild brief from cards?')) {
                          setDirty(false)
                          setBriefStale(false)
                          setBody(buildBrief(result, effectiveItems, checked))
                        }
                      }}
                    >
                      Reset brief edits
                    </button>
                  )}
                </div>
                <small>Edits stay in this draft until you refresh. Original client evidence stays unchanged.</small>
              </article>
            </aside>
          </section>
        )}

        <footer role="status">{notice}</footer>
      </main>
    </>
  )
}

createRoot(document.getElementById('root')!).render(<App />)

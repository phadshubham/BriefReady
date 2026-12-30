import React, { useState } from 'react'

type PreviewKind = 'turf' | 'checkout'
type ApplicantState = 'pending' | 'accepted' | 'rejected'

const INITIAL_APPLICANTS: Record<string, ApplicantState> = {
  Aarav: 'pending',
  Rohan: 'pending',
  Kabir: 'pending',
  Vikram: 'pending',
  Arjun: 'pending',
  Dev: 'pending',
  Nikhil: 'pending',
}

const turfChoices = [
  {
    name: 'Whole turf',
    flow: 'Pick a time → Reserve the pitch',
    impact: 'One group holds the entire time slot. Prevents partial-team drop-ins.',
    question: 'Can a small group reserve the whole pitch at full price?',
  },
  {
    name: 'Open match',
    flow: 'Browse games → Join a match',
    impact: 'Each player takes a place. The match closes automatically when full.',
    question: 'Who sets capacity and handles last-minute cancellations?',
  },
  {
    name: 'Find teammates',
    flow: 'Post a request → Accept players → Book',
    impact: 'The organizer fills the team before reserving a slot.',
    question: 'Does the organizer need to approve every player before booking?',
  },
] as const

const checkoutChoices = [
  {
    name: 'Guest checkout',
    flow: 'Cart → Shipping details → Place order',
    impact: 'Fastest conversion; order tracking relies on email/SMS link.',
    question: 'Should guest buyers track orders via a link without an account?',
  },
  {
    name: 'Mandatory account',
    flow: 'Cart → Sign up / Login → Checkout',
    impact: 'Centralized order history, but higher checkout drop-off.',
    question: 'Is account creation required before placing an order?',
  },
  {
    name: 'Optional account',
    flow: 'Guest checkout → Optional save account after order',
    impact: 'Balances conversion with repeat-customer order history.',
    question: 'Should buyers be offered one-click account creation after checkout?',
  },
] as const

export function Scope({ kind = 'turf' }: { kind?: PreviewKind }) {
  const [selected, select] = useState<number>(0)
  const slots = ['6:00 PM', '7:30 PM', '9:00 PM']
  const [selectedSlot, setSelectedSlot] = useState<string>(slots[0])
  const [reservedSlots, setReservedSlots] = useState<string[]>([])
  const [joined, setJoined] = useState(false)
  const [requiredPlayers, setRequiredPlayers] = useState<number>(5)
  const [applicants, setApplicants] = useState<Record<string, ApplicantState>>(INITIAL_APPLICANTS)
  const [simulatedOrder, setSimulatedOrder] = useState(false)

  function resetPreview() {
    setReservedSlots([])
    setJoined(false)
    setApplicants(INITIAL_APPLICANTS)
    setSimulatedOrder(false)
  }

  function handleRequiredChange(nextCount: number) {
    setRequiredPlayers(nextCount)
    // Prevent exceeding the newly selected team size
    setApplicants((prev) => {
      let kept = 0
      const updated: Record<string, ApplicantState> = {}
      for (const [name, state] of Object.entries(prev)) {
        if (state === 'accepted') {
          if (kept < nextCount) {
            updated[name] = 'accepted'
            kept++
          } else {
            updated[name] = 'pending'
          }
        } else {
          updated[name] = state
        }
      }
      return updated
    })
  }

  if (kind === 'checkout') {
    const option = checkoutChoices[selected]
    return (
      <article id="scope-preview" className="scope" aria-label="Hypothetical checkout comparison">
        <small>HYPOTHETICAL PREVIEW · EXCLUDED FROM YOUR BRIEF</small>
        <h3>How should customers check out?</h3>
        <nav aria-label="Possible checkout flows">
          {checkoutChoices.map((choice, index) => (
            <button
              key={choice.name}
              type="button"
              aria-pressed={selected === index}
              onClick={() => {
                select(index)
                setSimulatedOrder(false)
              }}
            >
              {choice.name}
            </button>
          ))}
        </nav>
        <section aria-live="polite">
          <h4>{option.flow}</h4>
          <p>{option.impact}</p>
          <div className="scope-sim">
            <button type="button" onClick={() => setSimulatedOrder(true)}>
              {simulatedOrder ? 'Simulated order placed ✓' : 'Simulate checkout step'}
            </button>
            {simulatedOrder && (
              <button type="button" className="secondary" onClick={resetPreview}>
                Reset preview
              </button>
            )}
          </div>
          <p className="scope-q">Ask the client — {option.question}</p>
        </section>
      </article>
    )
  }

  const option = turfChoices[selected]
  const isSlotReserved = reservedSlots.includes(selectedSlot)
  const acceptedCount = Object.values(applicants).filter((s) => s === 'accepted').length
  const remainingCount = Math.max(0, requiredPlayers - acceptedCount)
  const teamComplete = acceptedCount >= requiredPlayers

  return (
    <article id="scope-preview" className="scope" aria-label="Hypothetical turf booking comparison">
      <small>HYPOTHETICAL PREVIEW · EXCLUDED FROM YOUR BRIEF</small>
      <h3>What happens when the team is short?</h3>
      <nav aria-label="Possible booking flows">
        {turfChoices.map((choice, index) => (
          <button
            key={choice.name}
            type="button"
            aria-pressed={selected === index}
            onClick={() => {
              select(index)
              setJoined(false)
            }}
          >
            {choice.name}
          </button>
        ))}
      </nav>
      <section aria-live="polite">
        <h4>{option.flow}</h4>
        <p>{option.impact}</p>

        {selected === 0 && (
          <div className="scope-sim">
            {slots.map((slot) => (
              <button
                key={slot}
                type="button"
                className="secondary"
                aria-pressed={selectedSlot === slot}
                onClick={() => setSelectedSlot(slot)}
              >
                {slot} {reservedSlots.includes(slot) ? '(Reserved)' : ''}
              </button>
            ))}
            <button
              type="button"
              disabled={isSlotReserved}
              onClick={() => setReservedSlots((prev) => [...prev, selectedSlot])}
            >
              {isSlotReserved ? `${selectedSlot} reserved (blocked)` : `Reserve ${selectedSlot}`}
            </button>
            {reservedSlots.length > 0 && (
              <button type="button" className="secondary" onClick={resetPreview}>
                Reset preview
              </button>
            )}
          </div>
        )}

        {selected === 1 && (
          <div className="scope-sim">
            <b>Example match · {joined ? '10 of 10 · Full' : '9 of 10 · One place left'}</b>
            <button type="button" onClick={() => setJoined(!joined)}>
              {joined ? 'Leave example match' : 'Join last place'}
            </button>
          </div>
        )}

        {selected === 2 && (
          <div className="scope-sim">
            <label htmlFor="req-players">Needed:</label>
            <select
              id="req-players"
              value={requiredPlayers}
              onChange={(e) => handleRequiredChange(Number(e.target.value))}
            >
              <option value={3}>3 players</option>
              <option value={5}>5 players</option>
              <option value={7}>7 players</option>
            </select>
            <span>
              Filled: {acceptedCount} / {requiredPlayers} · {teamComplete ? 'Team complete ✓' : `Remaining: ${remainingCount}`}
            </span>
            <div className="applicants-grid">
              {Object.entries(applicants).map(([name, state]) => (
                <div key={name} className="applicant-chip">
                  <span>
                    {name} ({state})
                  </span>
                  <button
                    type="button"
                    className="secondary"
                    disabled={state === 'accepted' || teamComplete}
                    onClick={() => setApplicants((a) => ({ ...a, [name]: 'accepted' }))}
                  >
                    Accept
                  </button>
                  <button
                    type="button"
                    className="secondary"
                    disabled={state === 'rejected'}
                    onClick={() => setApplicants((a) => ({ ...a, [name]: 'rejected' }))}
                  >
                    Reject
                  </button>
                </div>
              ))}
            </div>
            <button type="button" className="secondary" onClick={resetPreview}>
              Reset preview
            </button>
          </div>
        )}

        <p className="scope-q">Ask the client — {option.question}</p>
      </section>
    </article>
  )
}

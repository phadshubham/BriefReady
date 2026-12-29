import React, {useState} from 'react'

const choices = [
  {name:'Whole turf', flow:'Pick a time → Reserve the pitch', impact:'One group holds the entire time slot.', question:'Can a small group reserve the whole pitch?'},
  {name:'Open match', flow:'Browse games → Join a match', impact:'Each player takes a place. The match closes when full.', question:'Who sets capacity and handles cancellations?'},
  {name:'Find teammates', flow:'Post a request → Accept players → Book', impact:'The organizer fills the team before reserving a slot.', question:'Does the organizer need to approve every player?'}
] as const

export function Scope(){
  const [selected,select]=useState<number>(0)
  const option=choices[selected]
  const [joined,join]=useState(false)
  return <article className="scope">
    <small>HYPOTHETICAL · EXCLUDED FROM YOUR BRIEF</small>
    <h3>What happens when the team is short?</h3>
    <nav aria-label="Possible booking flows">
      {choices.map((choice,index)=><button key={choice.name} aria-pressed={selected===index}
        onClick={()=>{select(index);join(false)}}>{choice.name}</button>)}
    </nav>
    <section aria-live="polite">
      <h4>{option.flow}</h4>
      <p>{option.impact}</p>
      {selected===1 && <div>
        <b>Example match · {joined?'10 of 10 · Full':'9 of 10 · One place left'}</b>
        <button onClick={()=>join(!joined)}>{joined?'Leave example match':'Join last place'}</button>
      </div>}
      <p>Ask the client — {option.question}</p>
    </section>
  </article>
}

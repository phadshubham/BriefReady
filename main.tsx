import {Scope} from './Scope'
import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'

type Item={id:string,category:string,claim:string,status:'Confirmed'|'Unclear'|'Missing',quote:string|null,start:number|null,end:number|null,priority:number,question:string,dependencies:string[],decision:string|null}
type Review={items:Item[],original:string,mode:string}
const sample='I run a football turf. I want people to book games online, even if they don’t have a full team. Keep it simple. We need it before the league starts.'
const groups=['Confirmed','Unclear','Missing'] as const
function draft(r:Review){
 const confirmed=r.items.filter(i=>i.status==='Confirmed')
 const questions=Array.from(new Set([...r.items].sort((a,b)=>a.priority-b.priority).map(i=>i.question).filter(Boolean))).slice(0,5)
 return [
 'PROJECT BRIEF',...confirmed.map(i=>i.claim),...(!confirmed.length?['Scope to be confirmed']:[]),
 '', 'DELIVERABLES & CONSTRAINTS',...confirmed.map(i=>'[ ] '+i.claim),...(!confirmed.length?['To be confirmed']:[]),
 '', 'TO BE CONFIRMED',...r.items.filter(i=>i.status!=='Confirmed').map(i=>'• '+i.claim),
 '', 'CLIENT QUESTIONS',...questions.map((q,n)=>(n+1)+'. '+q),
 '', 'ORIGINAL REQUEST','“'+r.original+'”'].join('\n')
}
function App(){
 const [input,setInput]=useState(''),[result,setResult]=useState<Review>(),[body,setBody]=useState(''),[busy,setBusy]=useState(false),[notice,setNotice]=useState('')
 async function run(){
  if(result && body!==draft(result) && !confirm('Replace your edited draft?'))return
  setBusy(true);setNotice('')
  try{
   const res=await fetch('/api/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:input})})
   if(!res.ok)throw Error()
   const r:Review=await res.json()
   setResult(r);setBody(draft(r))
   requestAnimationFrame(()=>document.getElementById('review')?.scrollIntoView())
  }catch{setNotice('Review failed. Check the local server and retry.')}
  finally{setBusy(false)}
 }
 async function copy(questionsOnly=false){
  const value=questionsOnly ? body.match(/(?:^|\n)CLIENT QUESTIONS\n([\s\S]*?)\n\nORIGINAL REQUEST\n/)?.[1]?.trim() : body
  if(!value){setNotice('No questions found. Select the edited section manually.');return}
  try{await navigator.clipboard.writeText(value);setNotice(questionsOnly?'Questions copied':'Draft copied')}
  catch{const field=document.getElementById('draft') as HTMLTextAreaElement;field.focus();const start=body.indexOf(value);field.setSelectionRange(start,start+value.length);setNotice('Text selected. Use your device’s Copy command.')}
 }
 return <><header><b><span>✓</span> BriefReady</b><small>Local workspace</small></header>
 <main><section className="intro"><small>01 / CLIENT INPUT</small><h1>From request to brief.</h1>
 <p>Check what’s agreed, find the gaps and prepare questions for your client.</p>
 <article><div><label htmlFor="input">Client request</label><button className="link" disabled={busy} onClick={()=>setInput(sample)}>Try turf example ↗</button></div>
 <textarea id="input" disabled={busy} maxLength={4000} value={input} onChange={e=>setInput(e.target.value)} placeholder="Paste a message, email or project idea here…" />
 <div><small>{input.length} / 4000</small><button disabled={!input.trim()||busy} onClick={run}>{busy?'Checking Ollama…':'Review request →'}</button></div></article></section>
 {result&&<section id="review"><small>02 / {result.mode}</small><h2>Scope review</h2>
 <blockquote>{result.original}</blockquote>
 {result.items.some(i=>i.id==="team") && /\b(turf|football|soccer|pitch)\b/i.test(result.original) && <Scope key={result.original}/> }
 <aside><section>{groups.map(g=>{
 const rows=result.items.filter(i=>i.status===g)
 return <article key={g}><strong className={g}>{g} · {rows.length}</strong>
 {!rows.length&&<p>None identified</p>}
 {rows.map(i=><p key={i.id}>{i.quote?<><small>{i.category}{i.priority===0?' · Possible conflict':''}</small><br/>{i.claim!==i.quote&&<b>{i.claim} </b>}“{i.quote}”</>:i.claim}</p>)}</article>})}</section>
 <article><div><label htmlFor="draft">Editable brief</label><button onClick={()=>copy()}>Copy brief</button></div>
 <textarea id="draft" value={body} onChange={e=>{setBody(e.target.value);setNotice('')}}/>
 <button className="link" onClick={()=>copy(true)}>Copy questions only</button><br/>
 <small>Edits stay in this draft until you refresh. Evidence stays unchanged.</small></article></aside></section>}
 <footer role="status">{notice}</footer></main></>
}
createRoot(document.getElementById('root')!).render(<App/>)

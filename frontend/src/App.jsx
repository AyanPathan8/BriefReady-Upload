import { useState } from 'react'
import DraftEditor from './components/DraftEditor.jsx'
import Findings from './components/Findings.jsx'
import OriginalRequest from './components/OriginalRequest.jsx'
import { API, SAMPLE, BUTTON, BOX } from './constants.js'
import { draft } from './draft.js'

export default function App() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [docs, setDocs] = useState({})
  const [busy, setBusy] = useState(false)
  const [note, setNote] = useState('')

  async function analyze() {
    if (text.trim().length < 20)
      return setNote('Paste at least 20 characters of the client’s message.')
    setBusy(true)
    setNote('')
    setResult(null)
    try {
      const res = await fetch(`${API}/api/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
        signal: AbortSignal.timeout(130000),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail)
      if (!data.findings.length)
        return setNote(
          'No project details found. Paste the client’s request and try again.',
        )
      setResult({ ...data, source: text.trim() })
      setDocs(draft(data))
    } catch (e) {
      setNote(
        e.name === 'Error' && e.message
          ? e.message
          : 'Could not reach the server. Wait a minute and try again.',
      )
    } finally {
      setBusy(false)
    }
  }

  async function copy(name) {
    try {
      await navigator.clipboard.writeText(docs[name])
      setNote(`${name} copied.`)
    } catch {
      setNote('Copy failed. Select the text and copy it manually.')
    }
  }

  return (
    <main className="mx-auto max-w-4xl space-y-6 p-4 sm:p-8">
      <header>
        <h1 className="text-3xl font-bold">BriefReady</h1>
        <p>
          Turn a vague client message into a project brief you can check against their own
          words.
        </p>
      </header>
      <section className="space-y-2">
        <label htmlFor="req" className="font-semibold">
          Paste the client’s request
        </label>
        <textarea
          id="req"
          rows="7"
          maxLength="5000"
          className={BOX}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Example: Need a simple app for our shop soon…"
        />
        <p className="text-sm text-slate-600">
          {text.length}/5000. Don’t paste passwords, payment or sensitive details. The
          text is sent to Google Gemini for analysis (
          <a
            className="underline"
            href="https://ai.google.dev/gemini-api/terms"
            target="_blank"
            rel="noreferrer"
          >
            data terms
          </a>
          ).
        </p>
        <div className="flex flex-wrap gap-3">
          <button className={BUTTON} disabled={busy} onClick={analyze}>
            {busy ? 'Analyzing…' : 'Analyze request'}
          </button>
          <button className="underline" disabled={busy} onClick={() => setText(SAMPLE)}>
            Try an example
          </button>
        </div>
        {busy && (
          <p role="status">This can take up to a minute if the server was asleep.</p>
        )}
        {note && (
          <p role="status" className="font-medium">
            {note}
          </p>
        )}
      </section>
      {result && (
        <>
          {result.mode === 'basic' && (
            <p role="alert" className="rounded-md bg-amber-100 p-3">
              The AI is unavailable, so this is a basic rule-based check. Review it carefully,
              or press Analyze request again in a minute.
            </p>
          )}
          <section>
            <h2 className="text-xl font-semibold">Original request</h2>
            <p className="whitespace-pre-wrap break-words rounded-md bg-white p-3">
              <OriginalRequest text={result.source} findings={result.findings} />
            </p>
            {result.vague.length > 0 && (
              <p className="mt-2">
                Vague words to clarify: <strong>{result.vague.join(', ')}</strong>
              </p>
            )}
          </section>
          <Findings findings={result.findings} />
          {Object.entries(docs).map(([name, value]) => (
            <DraftEditor
              key={name}
              name={name}
              value={value}
              onChange={(v) => setDocs({ ...docs, [name]: v })}
              onCopy={() => copy(name)}
            />
          ))}
          {note && (
            <p
              role="status"
              className="sticky bottom-2 rounded-md bg-slate-900 p-2 text-white"
            >
              {note}
            </p>
          )}
        </>
      )}
    </main>
  )
}

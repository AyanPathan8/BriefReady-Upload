import { TONE } from '../constants.js'

export default function OriginalRequest({ text, findings }) {
  const quotes = findings
    .map((f) => f.quote)
    .filter(Boolean)
    .sort((a, b) => b.length - a.length)
  if (!quotes.length) return text
  const re = new RegExp(
    `(${quotes.map((q) => q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`,
    'gi',
  )
  return text.split(re).map((part, i) =>
    i % 2 ? (
      <mark
        key={i}
        className={
          TONE[findings.find((f) => f.quote.toLowerCase() === part.toLowerCase())?.status]
        }
      >
        {part}
      </mark>
    ) : (
      part
    ),
  )
}

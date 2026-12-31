import { TONE } from '../constants.js'

export default function Findings({ findings }) {
  return (
    <section className="grid gap-3 md:grid-cols-3">
      {Object.keys(TONE).map((s) => {
        const items = findings.filter((f) => f.status === s)
        return (
          <div key={s} className={`rounded-md p-3 ${TONE[s]}`}>
            <h2 className="font-semibold">
              {s} ({items.length})
            </h2>
            <ul className="space-y-2">
              {items.map((f, i) => (
                <li key={i}>
                  {f.detail}
                  {f.quote && <q className="block text-sm text-slate-700">{f.quote}</q>}
                </li>
              ))}
            </ul>
          </div>
        )
      })}
    </section>
  )
}

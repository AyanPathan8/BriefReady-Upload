import { BUTTON, BOX } from '../constants.js'

export default function DraftEditor({ name, value, onChange, onCopy }) {
  return (
    <section className="space-y-2">
      <label htmlFor={name} className="block text-xl font-semibold">
        {name}
      </label>
      <textarea
        id={name}
        rows="9"
        className={BOX}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
      <button className={BUTTON} onClick={onCopy}>
        Copy {name.toLowerCase()}
      </button>
    </section>
  )
}

export function draft({ findings, questions }) {
  const list = (items, empty) => items.map((f) => `- ${f.detail}`).join('\n') || empty
  const sure = findings.filter((f) => f.status === 'Confirmed')
  const open = findings.filter((f) => f.status !== 'Confirmed')
  const work = sure.filter((f) => ['deliverable', 'feature'].includes(f.category))
  return {
    'Project brief': `Confirmed requirements\n${sure.map((f) => `- ${f.detail} (client: "${f.quote}")`).join('\n') || '- To be confirmed'}\n\nTo be confirmed\n${list(open, '- Nothing flagged. Please still review.')}`,
    'Deliverables checklist':
      work.map((f) => `[ ] ${f.detail}`).join('\n') || 'To be confirmed',
    'Questions for the client':
      questions.map((q, i) => `${i + 1}. ${q}`).join('\n') || 'No questions suggested.',
  }
}

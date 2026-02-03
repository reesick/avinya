interface NotePanelProps {
  notes: string
}

const NotePanel = ({ notes }: NotePanelProps) => {
  return (
    <aside className="bg-white rounded-xl border border-gray-200 p-4">
      <h3 className="font-semibold text-gray-900 mb-2">Notes</h3>
      <p className="text-sm text-gray-600 whitespace-pre-wrap">{notes}</p>
    </aside>
  )
}

export default NotePanel

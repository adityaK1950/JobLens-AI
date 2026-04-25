import React, { useEffect, useState } from 'react'
import axios from 'axios'
import type { DocumentListItem } from '../types'

interface Props {
  onSelect: (documentId: string) => void
  currentDocumentId: string | null
  refreshTrigger: number
}

export default function DocumentHistory({ onSelect, currentDocumentId, refreshTrigger }: Props) {
  const [docs, setDocs] = useState<DocumentListItem[]>([])
  const [deleting, setDeleting] = useState<string | null>(null)

  const load = () => {
    axios.get<DocumentListItem[]>('/documents').then(r => setDocs(r.data)).catch(() => {})
  }

  useEffect(() => { load() }, [refreshTrigger])

  const handleDelete = async (e: React.MouseEvent, docId: string) => {
    e.stopPropagation()
    if (!confirm('Delete this document?')) return
    setDeleting(docId)
    try {
      await axios.delete(`/documents/${docId}`)
      setDocs(prev => prev.filter(d => d.document_id !== docId))
    } catch {
      alert('Failed to delete document.')
    } finally {
      setDeleting(null)
    }
  }

  if (docs.length === 0) return null

  return (
    <div style={{ marginBottom: 24 }}>
      <h3 style={{ fontSize: 13, color: '#64748b', marginBottom: 10, textTransform: 'uppercase', letterSpacing: 1 }}>
        Previous Documents
      </h3>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        {docs.map(doc => (
          <div
            key={doc.document_id}
            onClick={() => doc.status === 'ready' && onSelect(doc.document_id)}
            style={{
              display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              padding: '10px 14px', borderRadius: 8,
              background: currentDocumentId === doc.document_id ? '#1e3a5f' : '#1e293b',
              border: `1px solid ${currentDocumentId === doc.document_id ? '#0284c7' : '#334155'}`,
              cursor: doc.status === 'ready' ? 'pointer' : 'default',
              transition: 'background 0.15s',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
              <span style={{ fontSize: 16 }}>
                {doc.status === 'ready' ? '📄' : doc.status === 'processing' ? '⏳' : '❌'}
              </span>
              <div style={{ minWidth: 0 }}>
                <p style={{ fontSize: 13, color: '#f1f5f9', margin: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: 200 }}>
                  {doc.filename}
                </p>
                <p style={{ fontSize: 11, color: '#64748b', margin: 0 }}>
                  {new Date(doc.uploaded_at).toLocaleDateString()}
                </p>
              </div>
            </div>
            <button
              onClick={e => handleDelete(e, doc.document_id)}
              disabled={deleting === doc.document_id}
              style={{
                background: 'none', border: 'none', cursor: 'pointer',
                color: '#64748b', fontSize: 16, padding: '2px 6px',
                borderRadius: 4, flexShrink: 0,
              }}
              title="Delete document"
            >
              {deleting === doc.document_id ? '...' : '🗑'}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

import React, { useEffect, useState } from 'react'
import axios from 'axios'
import type { SummaryResponse } from '../types'

interface Props {
  documentId: string
}

export default function SummaryPanel({ documentId }: Props) {
  const [data, setData] = useState<SummaryResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    axios
      .get<SummaryResponse>(`/documents/${documentId}/summary`)
      .then(({ data }) => setData(data))
      .catch(() => setError('Failed to load summary.'))
      .finally(() => setLoading(false))
  }, [documentId])

  if (loading) {
    return <p style={{ padding: 16 }}>Loading summary…</p>
  }

  if (error) {
    return <p role="alert" style={{ color: '#f87171', padding: 16 }}>{error}</p>
  }

  if (!data) return null

  return (
    <div style={{ padding: 16, display: 'flex', flexDirection: 'column', gap: 20 }}>
      <section>
        <h2 style={{ fontSize: 18, marginBottom: 8, color: '#38bdf8' }}>Summary</h2>
        <p style={{ lineHeight: 1.6 }}>{data.summary}</p>
      </section>

      {data.key_points.length > 0 && (
        <section>
          <h2 style={{ fontSize: 18, marginBottom: 8, color: '#38bdf8' }}>Key Points</h2>
          <ul style={{ paddingLeft: 20, display: 'flex', flexDirection: 'column', gap: 6 }}>
            {data.key_points.map((point, i) => (
              <li key={i} style={{ lineHeight: 1.5 }}>{point}</li>
            ))}
          </ul>
        </section>
      )}

      {data.faqs.length > 0 && (
        <section>
          <h2 style={{ fontSize: 18, marginBottom: 8, color: '#38bdf8' }}>FAQs</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {data.faqs.map((faq, i) => (
              <div key={i}>
                <p style={{ fontWeight: 600, marginBottom: 4 }}>Q: {faq.question}</p>
                <p style={{ color: '#cbd5e1' }}>A: {faq.answer}</p>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}

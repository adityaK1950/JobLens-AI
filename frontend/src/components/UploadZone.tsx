import React, { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'
import type { UploadResponse } from '../types'

interface Props {
  onUploadSuccess: (data: UploadResponse) => void
  onProcessing: (v: boolean) => void
  isProcessing: boolean
}

const ACCEPTED_TYPES = {
  'application/pdf': ['.pdf'],
  'text/plain': ['.txt'],
  'text/markdown': ['.md'],
}

export default function UploadZone({ onUploadSuccess, onProcessing, isProcessing }: Props) {
  const [error, setError] = useState<string | null>(null)

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: ACCEPTED_TYPES,
    multiple: false,
    disabled: isProcessing,
    onDropAccepted: async ([file]) => {
      setError(null)
      onProcessing(true)
      try {
        const form = new FormData()
        form.append('file', file)
        const { data } = await axios.post<UploadResponse>('/documents', form)
        onUploadSuccess(data)
      } catch {
        setError('Upload failed. Please try again.')
        onProcessing(false)
      }
    },
    onDropRejected: () => {
      setError('Unsupported file type. Please upload a PDF, TXT, or MD file.')
    },
  })

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16, padding: 32 }}>
      <div
        {...getRootProps()}
        style={{
          border: '2px dashed #475569',
          borderRadius: 12,
          padding: '48px 64px',
          textAlign: 'center',
          cursor: isProcessing ? 'not-allowed' : 'pointer',
          background: isDragActive ? '#1e293b' : 'transparent',
          opacity: isProcessing ? 0.6 : 1,
          transition: 'background 0.2s',
        }}
      >
        <input {...getInputProps()} />
        {isProcessing ? (
          <p>⏳ Uploading…</p>
        ) : isDragActive ? (
          <p>Drop the file here…</p>
        ) : (
          <p>Drag &amp; drop a PDF, TXT, or MD file here, or click to select</p>
        )}
      </div>
      {error && (
        <p role="alert" style={{ color: '#f87171' }}>{error}</p>
      )}
    </div>
  )
}

'use client'

import { useState, useEffect } from 'react'
import { Download, FileText, CheckCircle, Package, ExternalLink } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { api } from '@/lib/api'
import { formatBytes } from '@/lib/utils'
import Link from 'next/link'

export function DownloadStep() {
  const { job, excelFile } = useJobStore()
  const [documents, setDocuments] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const loadDocuments = async () => {
      if (!job) return

      try {
        const result = await api.listDocuments(job.id)
        setDocuments(result.documents || [])
      } catch (err) {
        console.error('Failed to load documents', err)
      } finally {
        setIsLoading(false)
      }
    }

    loadDocuments()
  }, [job])

  if (!job) return null

  const successfulDocs = documents.filter((d) => d.status === 'completed')
  const failedDocs = documents.filter((d) => d.status === 'failed')

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold mb-2">Download Documents</h2>
        <p className="text-foreground-secondary">
          Your documents are ready! Download them individually or as a ZIP file.
        </p>
      </div>

      {/* Success Banner */}
      <div className="card bg-success/5 border-success/30 text-center py-8">
        <CheckCircle className="w-16 h-16 text-success mx-auto mb-4" />
        <h3 className="text-2xl font-bold text-success mb-2">Generation Complete!</h3>
        <p className="text-foreground-secondary">
          Successfully generated <strong>{successfulDocs.length}</strong> of{' '}
          <strong>{documents.length}</strong> documents.
        </p>
      </div>

      {/* Download All Button */}
      <div className="card text-center">
        <Package className="w-12 h-12 text-primary mx-auto mb-4" />
        <h3 className="text-lg font-semibold mb-2">Download All Documents</h3>
        <p className="text-sm text-foreground-secondary mb-4">
          Get all {successfulDocs.length} documents in a single ZIP file.
        </p>
        <a
          href={api.getDownloadUrl(job.id)}
          download
          className="btn-primary inline-flex items-center"
        >
          <Download className="w-4 h-4 mr-2" />
          Download ZIP
        </a>
      </div>

      {/* Document List */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold">Generated Documents</h3>
          <span className="text-sm text-foreground-muted">
            {successfulDocs.length} successful, {failedDocs.length} failed
          </span>
        </div>

        {isLoading ? (
          <div className="text-center py-8 text-foreground-muted">Loading...</div>
        ) : (
          <div className="divide-y divide-border max-h-96 overflow-y-auto">
            {documents.map((doc, index) => (
              <div
                key={doc.id || index}
                className="flex items-center justify-between py-3"
              >
                <div className="flex items-center space-x-3">
                  <FileText className={`w-5 h-5 ${doc.status === 'completed' ? 'text-primary' : 'text-error'}`} />
                  <div>
                    <p className="font-medium text-sm">{doc.filename || `Document ${doc.row_index + 1}`}</p>
                    <p className="text-xs text-foreground-muted">
                      Row {doc.row_index + 1}
                      {doc.file_size && ` • ${formatBytes(doc.file_size)}`}
                    </p>
                  </div>
                </div>
                {doc.status === 'completed' ? (
                  <span className="badge-success">Ready</span>
                ) : (
                  <span className="badge-error" title={doc.error_message}>Failed</span>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* New Job Button */}
      <div className="text-center pt-4">
        <Link href="/" className="btn-secondary">
          Start New Job
          <ExternalLink className="w-4 h-4 ml-2" />
        </Link>
      </div>
    </div>
  )
}

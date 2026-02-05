'use client'

import { useState } from 'react'
import { ArrowRight, ArrowLeft, Eye, FileText, Loader2 } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { api } from '@/lib/api'
import { formatBytes } from '@/lib/utils'

export function PreviewStep() {
  const { job, setCurrentStep, setError } = useJobStore()
  const [isLoading, setIsLoading] = useState(false)
  const [previews, setPreviews] = useState<any[]>([])
  const [generated, setGenerated] = useState(false)

  if (!job) return null

  const handleGeneratePreview = async () => {
    setIsLoading(true)
    setError(null)

    try {
      const result = await api.generatePreview(job.id, 3)
      setPreviews(result.documents || [])
      setGenerated(true)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate preview')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold mb-2">Preview Documents</h2>
        <p className="text-foreground-secondary">
          Generate a few sample documents to review before bulk generation.
        </p>
      </div>

      {/* Preview Action */}
      {!generated ? (
        <div className="card text-center py-12">
          <Eye className="w-16 h-16 text-foreground-muted mx-auto mb-4" />
          <h3 className="text-xl font-semibold mb-2">Generate Preview Documents</h3>
          <p className="text-foreground-secondary mb-6 max-w-md mx-auto">
            We'll generate 3 sample documents so you can verify everything looks correct
            before generating all documents.
          </p>
          <button
            onClick={handleGeneratePreview}
            disabled={isLoading}
            className="btn-primary"
          >
            {isLoading ? (
              <>
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                Generating Previews...
              </>
            ) : (
              <>
                <Eye className="w-4 h-4 mr-2" />
                Generate 3 Preview Documents
              </>
            )}
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold">Preview Documents</h3>
            <button onClick={handleGeneratePreview} disabled={isLoading} className="btn-ghost text-sm">
              {isLoading ? 'Regenerating...' : 'Regenerate'}
            </button>
          </div>

          <div className="grid gap-4">
            {previews.map((doc, index) => (
              <div key={index} className="card flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center">
                    <FileText className="w-6 h-6 text-primary" />
                  </div>
                  <div>
                    <p className="font-medium">{doc.filename}</p>
                    <p className="text-sm text-foreground-muted">
                      Row {doc.row_index + 1} • {doc.file_size ? formatBytes(doc.file_size) : 'Generated'}
                    </p>
                  </div>
                </div>
                {doc.error ? (
                  <span className="badge-error">{doc.error}</span>
                ) : (
                  <span className="badge-success">Ready</span>
                )}
              </div>
            ))}
          </div>

          {previews.every((p) => !p.error) && (
            <div className="p-4 bg-success/10 border border-success/20 rounded-lg text-center">
              <p className="text-success font-medium">
                ✓ All preview documents generated successfully!
              </p>
              <p className="text-sm text-foreground-secondary mt-1">
                You're ready to generate all documents.
              </p>
            </div>
          )}
        </div>
      )}

      {/* Navigation */}
      <div className="flex justify-between">
        <button onClick={() => setCurrentStep(3)} className="btn-secondary">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Validation
        </button>
        <button
          onClick={() => setCurrentStep(5)}
          disabled={!generated || previews.some((p) => p.error)}
          className="btn-primary"
        >
          Continue to Generate
          <ArrowRight className="w-4 h-4 ml-2" />
        </button>
      </div>
    </div>
  )
}

'use client'

import { useState, useEffect } from 'react'
import { ArrowLeft, Zap, Loader2, CheckCircle, XCircle } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { api } from '@/lib/api'

export function GenerateStep() {
  const { job, excelFile, setJob, setCurrentStep, setError } = useJobStore()
  const [isGenerating, setIsGenerating] = useState(false)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [progress, setProgress] = useState({
    percent: 0,
    processed: 0,
    total: 0,
    successful: 0,
    failed: 0,
    status: 'pending',
  })

  if (!job || !excelFile) return null

  // Poll for progress when generating
  useEffect(() => {
    let interval: NodeJS.Timeout

    if (isGenerating && taskId) {
      interval = setInterval(async () => {
        try {
          const result = await api.getGenerationProgress(job.id)
          setProgress({
            percent: result.progress_percent,
            processed: result.processed_rows,
            total: result.total_rows,
            successful: result.successful_docs,
            failed: result.failed_docs,
            status: result.status,
          })

          if (result.status === 'completed' || result.status === 'failed') {
            setIsGenerating(false)
            if (result.status === 'completed') {
              setCurrentStep(6)
            }
          }
        } catch (err) {
          console.error('Failed to fetch progress', err)
        }
      }, 1000)
    }

    return () => {
      if (interval) clearInterval(interval)
    }
  }, [isGenerating, taskId, job.id, setCurrentStep])

  const handleStartGeneration = async () => {
    setIsGenerating(true)
    setError(null)

    try {
      const result = await api.startGeneration(job.id)
      setTaskId(result.task_id)
      setProgress({
        percent: 0,
        processed: 0,
        total: result.total_documents,
        successful: 0,
        failed: 0,
        status: 'generating',
      })
    } catch (err: any) {
      setIsGenerating(false)
      setError(err.response?.data?.detail || 'Failed to start generation')
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold mb-2">Generate Documents</h2>
        <p className="text-foreground-secondary">
          Generate all {excelFile.row_count} documents from your Excel data.
        </p>
      </div>

      {/* Generation Card */}
      <div className="card">
        {!isGenerating && progress.status !== 'completed' && progress.status !== 'failed' ? (
          <div className="text-center py-8">
            <div className="w-20 h-20 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-6">
              <Zap className="w-10 h-10 text-primary" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Ready to Generate</h3>
            <p className="text-foreground-secondary mb-6 max-w-md mx-auto">
              You're about to generate <strong>{excelFile.row_count} documents</strong>. 
              This process will run in the background.
            </p>
            <button onClick={handleStartGeneration} className="btn-primary text-lg px-8 py-3">
              <Zap className="w-5 h-5 mr-2" />
              Start Generation
            </button>
          </div>
        ) : (
          <div className="py-6">
            {/* Progress Header */}
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-3">
                {progress.status === 'generating' && (
                  <Loader2 className="w-6 h-6 text-primary animate-spin" />
                )}
                {progress.status === 'completed' && (
                  <CheckCircle className="w-6 h-6 text-success" />
                )}
                {progress.status === 'failed' && (
                  <XCircle className="w-6 h-6 text-error" />
                )}
                <span className="font-semibold text-lg">
                  {progress.status === 'generating' && 'Generating Documents...'}
                  {progress.status === 'completed' && 'Generation Complete!'}
                  {progress.status === 'failed' && 'Generation Failed'}
                </span>
              </div>
              <span className="text-2xl font-bold text-primary">
                {progress.percent}%
              </span>
            </div>

            {/* Progress Bar */}
            <div className="w-full h-4 bg-background-tertiary rounded-full overflow-hidden mb-6">
              <div
                className="h-full bg-primary transition-all duration-500 ease-out"
                style={{ width: `${progress.percent}%` }}
              />
            </div>

            {/* Stats */}
            <div className="grid grid-cols-4 gap-4 text-center">
              <div className="p-4 bg-background-tertiary rounded-lg">
                <p className="text-2xl font-bold text-foreground">{progress.processed}</p>
                <p className="text-sm text-foreground-muted">Processed</p>
              </div>
              <div className="p-4 bg-background-tertiary rounded-lg">
                <p className="text-2xl font-bold text-foreground">{progress.total}</p>
                <p className="text-sm text-foreground-muted">Total</p>
              </div>
              <div className="p-4 bg-background-tertiary rounded-lg">
                <p className="text-2xl font-bold text-success">{progress.successful}</p>
                <p className="text-sm text-foreground-muted">Successful</p>
              </div>
              <div className="p-4 bg-background-tertiary rounded-lg">
                <p className="text-2xl font-bold text-error">{progress.failed}</p>
                <p className="text-sm text-foreground-muted">Failed</p>
              </div>
            </div>

            {/* Live Log */}
            {progress.status === 'generating' && (
              <div className="mt-6 p-4 bg-background-tertiary rounded-lg font-mono text-sm">
                <p className="text-foreground-muted">
                  Processing row {progress.processed} of {progress.total}...
                </p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="flex justify-between">
        <button
          onClick={() => setCurrentStep(4)}
          disabled={isGenerating}
          className="btn-secondary"
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Preview
        </button>
        {progress.status === 'completed' && (
          <button onClick={() => setCurrentStep(6)} className="btn-primary">
            Go to Download
          </button>
        )}
      </div>
    </div>
  )
}

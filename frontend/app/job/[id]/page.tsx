'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { useJobStore, STEP_LABELS, WorkflowStep } from '@/lib/store'
import { api } from '@/lib/api'
import { Stepper } from '@/components/Stepper'
import { UploadStep } from '@/components/steps/UploadStep'
import { MappingStep } from '@/components/steps/MappingStep'
import { ValidationStep } from '@/components/steps/ValidationStep'
import { PreviewStep } from '@/components/steps/PreviewStep'
import { GenerateStep } from '@/components/steps/GenerateStep'
import { DownloadStep } from '@/components/steps/DownloadStep'
import { FileText, ArrowLeft } from 'lucide-react'
import Link from 'next/link'

export default function JobPage() {
  const params = useParams()
  const jobId = params.id as string
  const { job, setJob, currentStep, setCurrentStep, isLoading, setLoading, error, setError } = useJobStore()
  const [initialized, setInitialized] = useState(false)

  useEffect(() => {
    const loadJob = async () => {
      try {
        setLoading(true)
        const jobData = await api.getJob(jobId)
        setJob(jobData)
        setInitialized(true)
      } catch (err) {
        setError('Failed to load job')
        console.error(err)
      } finally {
        setLoading(false)
      }
    }

    if (jobId) {
      loadJob()
    }
  }, [jobId, setJob, setLoading, setError])

  const renderStep = () => {
    switch (currentStep) {
      case 1:
        return <UploadStep />
      case 2:
        return <MappingStep />
      case 3:
        return <ValidationStep />
      case 4:
        return <PreviewStep />
      case 5:
        return <GenerateStep />
      case 6:
        return <DownloadStep />
      default:
        return <UploadStep />
    }
  }

  if (!initialized) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-pulse text-foreground-secondary">Loading...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-background-secondary">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Link href="/" className="text-foreground-secondary hover:text-foreground transition">
                <ArrowLeft className="w-5 h-5" />
              </Link>
              <div className="flex items-center space-x-3">
                <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center">
                  <FileText className="w-5 h-5 text-white" />
                </div>
                <span className="font-semibold">DocuFlow AI</span>
              </div>
            </div>
            <div className="text-sm text-foreground-muted">
              Job: <code className="text-foreground-secondary">{jobId.slice(0, 8)}...</code>
            </div>
          </div>
        </div>
      </header>

      {/* Stepper */}
      <div className="border-b border-border bg-background-secondary">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Stepper
            steps={Object.entries(STEP_LABELS).map(([key, label]) => ({
              number: parseInt(key) as WorkflowStep,
              label,
            }))}
            currentStep={currentStep}
            onStepClick={(step) => setCurrentStep(step)}
          />
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {error && (
          <div className="mb-6 p-4 bg-error/10 border border-error/20 rounded-lg text-error">
            {error}
          </div>
        )}
        
        <div className="animate-fade-in">
          {renderStep()}
        </div>
      </main>
    </div>
  )
}

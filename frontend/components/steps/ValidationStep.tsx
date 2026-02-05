'use client'

import { ArrowRight, ArrowLeft, CheckCircle, XCircle, AlertTriangle } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { cn } from '@/lib/utils'

export function ValidationStep() {
  const { job, validation, setCurrentStep } = useJobStore()

  if (!job || !validation) return null

  const structuralErrors = validation.structural?.errors || []
  const structuralWarnings = validation.structural?.warnings || []
  const semanticErrors = validation.semantic?.errors || []
  const semanticWarnings = validation.semantic?.warnings || []

  const totalErrors = structuralErrors.length + semanticErrors.length
  const totalWarnings = structuralWarnings.length + semanticWarnings.length

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold mb-2">Validation Results</h2>
        <p className="text-foreground-secondary">
          Review validation results before generating documents.
        </p>
      </div>

      {/* Overall Status */}
      <div className={cn(
        'card flex items-center space-x-4',
        validation.is_valid ? 'border-success/30 bg-success/5' : 'border-error/30 bg-error/5'
      )}>
        {validation.is_valid ? (
          <>
            <CheckCircle className="w-12 h-12 text-success" />
            <div>
              <h3 className="text-xl font-semibold text-success">Validation Passed</h3>
              <p className="text-foreground-secondary">Your documents are ready to generate.</p>
            </div>
          </>
        ) : (
          <>
            <XCircle className="w-12 h-12 text-error" />
            <div>
              <h3 className="text-xl font-semibold text-error">Validation Failed</h3>
              <p className="text-foreground-secondary">Please fix the errors before continuing.</p>
            </div>
          </>
        )}
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 gap-4">
        <div className={cn(
          'card text-center',
          totalErrors > 0 ? 'border-error/30' : 'border-success/30'
        )}>
          <p className={cn(
            'text-3xl font-bold',
            totalErrors > 0 ? 'text-error' : 'text-success'
          )}>
            {totalErrors}
          </p>
          <p className="text-sm text-foreground-muted">Errors</p>
        </div>
        <div className={cn(
          'card text-center',
          totalWarnings > 0 ? 'border-warning/30' : 'border-success/30'
        )}>
          <p className={cn(
            'text-3xl font-bold',
            totalWarnings > 0 ? 'text-warning' : 'text-success'
          )}>
            {totalWarnings}
          </p>
          <p className="text-sm text-foreground-muted">Warnings</p>
        </div>
      </div>

      {/* Structural Validation */}
      <div className="card">
        <h3 className="font-semibold mb-4 flex items-center">
          {validation.structural?.is_valid ? (
            <CheckCircle className="w-5 h-5 text-success mr-2" />
          ) : (
            <XCircle className="w-5 h-5 text-error mr-2" />
          )}
          Structural Validation
        </h3>

        {structuralErrors.length > 0 && (
          <div className="mb-4">
            <p className="text-sm font-medium text-error mb-2">Errors</p>
            <div className="space-y-2">
              {structuralErrors.map((error: any, index: number) => (
                <ValidationItem key={index} item={error} type="error" />
              ))}
            </div>
          </div>
        )}

        {structuralWarnings.length > 0 && (
          <div>
            <p className="text-sm font-medium text-warning mb-2">Warnings</p>
            <div className="space-y-2">
              {structuralWarnings.map((warning: any, index: number) => (
                <ValidationItem key={index} item={warning} type="warning" />
              ))}
            </div>
          </div>
        )}

        {structuralErrors.length === 0 && structuralWarnings.length === 0 && (
          <p className="text-foreground-muted text-sm">No issues found.</p>
        )}
      </div>

      {/* Semantic Validation */}
      {validation.semantic && (
        <div className="card">
          <h3 className="font-semibold mb-4 flex items-center">
            {validation.semantic?.is_valid ? (
              <CheckCircle className="w-5 h-5 text-success mr-2" />
            ) : (
              <XCircle className="w-5 h-5 text-error mr-2" />
            )}
            Semantic Validation (AI)
          </h3>

          {semanticErrors.length > 0 && (
            <div className="mb-4">
              <p className="text-sm font-medium text-error mb-2">Errors</p>
              <div className="space-y-2">
                {semanticErrors.map((error: any, index: number) => (
                  <ValidationItem key={index} item={error} type="error" />
                ))}
              </div>
            </div>
          )}

          {semanticWarnings.length > 0 && (
            <div>
              <p className="text-sm font-medium text-warning mb-2">Warnings</p>
              <div className="space-y-2">
                {semanticWarnings.map((warning: any, index: number) => (
                  <ValidationItem key={index} item={warning} type="warning" />
                ))}
              </div>
            </div>
          )}

          {semanticErrors.length === 0 && semanticWarnings.length === 0 && (
            <p className="text-foreground-muted text-sm">No issues found.</p>
          )}
        </div>
      )}

      {/* Navigation */}
      <div className="flex justify-between">
        <button onClick={() => setCurrentStep(2)} className="btn-secondary">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Mapping
        </button>
        <button
          onClick={() => setCurrentStep(4)}
          disabled={!validation.is_valid}
          className="btn-primary"
        >
          Continue to Preview
          <ArrowRight className="w-4 h-4 ml-2" />
        </button>
      </div>
    </div>
  )
}

function ValidationItem({ item, type }: { item: any; type: 'error' | 'warning' }) {
  return (
    <div className={cn(
      'flex items-start space-x-3 p-3 rounded-lg',
      type === 'error' ? 'bg-error/10' : 'bg-warning/10'
    )}>
      {type === 'error' ? (
        <XCircle className="w-4 h-4 text-error flex-shrink-0 mt-0.5" />
      ) : (
        <AlertTriangle className="w-4 h-4 text-warning flex-shrink-0 mt-0.5" />
      )}
      <div>
        <p className={cn(
          'text-sm font-medium',
          type === 'error' ? 'text-error' : 'text-warning'
        )}>
          {item.code}
        </p>
        <p className="text-sm text-foreground-secondary">{item.message}</p>
        {item.field && (
          <code className="text-xs mt-1 px-1.5 py-0.5 bg-background-tertiary rounded">
            {item.field}
          </code>
        )}
      </div>
    </div>
  )
}

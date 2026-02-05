'use client'

import { useState } from 'react'
import { ArrowRight, ArrowLeft, Sparkles, AlertCircle, Check } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { api } from '@/lib/api'
import { cn, getConfidenceColor } from '@/lib/utils'

export function MappingStep() {
  const { job, template, excelFile, mapping, setMapping, setValidation, setCurrentStep, setError } = useJobStore()
  const [isValidating, setIsValidating] = useState(false)
  const [localMapping, setLocalMapping] = useState(mapping?.mapping_json || {})

  if (!job || !excelFile || !mapping) return null

  const placeholders = template?.placeholders || []
  const columns = excelFile.columns || []

  const handleMappingChange = (placeholder: string, column: string | null) => {
    const newMapping = {
      ...localMapping,
      [placeholder]: {
        ...localMapping[placeholder],
        column: column,
        confidence: column ? 1.0 : 0,
        method: 'manual',
      },
    }
    setLocalMapping(newMapping)
  }

  const handleContinue = async () => {
    setIsValidating(true)
    setError(null)

    try {
      // Save updated mapping if changed
      if (JSON.stringify(localMapping) !== JSON.stringify(mapping.mapping_json)) {
        await api.updateMapping(job.id, localMapping)
      }

      // Run validation
      const validation = await api.validate(job.id, true)
      setValidation(validation)
      setCurrentStep(3)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Validation failed')
    } finally {
      setIsValidating(false)
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold mb-2">Review Mapping</h2>
        <p className="text-foreground-secondary">
          Verify how Excel columns map to template placeholders. Adjust any incorrect mappings.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card text-center">
          <p className="text-3xl font-bold text-foreground">{mapping.mapped_count}</p>
          <p className="text-sm text-foreground-muted">Mapped</p>
        </div>
        <div className="card text-center">
          <p className="text-3xl font-bold text-warning">{mapping.unmapped_count}</p>
          <p className="text-sm text-foreground-muted">Unmapped</p>
        </div>
        <div className="card text-center">
          <p className="text-3xl font-bold text-primary">{mapping.average_confidence}%</p>
          <p className="text-sm text-foreground-muted">Confidence</p>
        </div>
      </div>

      {/* AI Badge */}
      {mapping.ai_assisted && (
        <div className="flex items-center space-x-2 text-sm text-accent">
          <Sparkles className="w-4 h-4" />
          <span>AI-assisted mapping applied</span>
        </div>
      )}

      {/* Mapping Table */}
      <div className="card overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-background-tertiary border-b border-border">
              <tr>
                <th className="text-left px-4 py-3 text-sm font-medium text-foreground-muted">
                  Placeholder
                </th>
                <th className="text-left px-4 py-3 text-sm font-medium text-foreground-muted">
                  Excel Column
                </th>
                <th className="text-center px-4 py-3 text-sm font-medium text-foreground-muted">
                  Confidence
                </th>
                <th className="text-center px-4 py-3 text-sm font-medium text-foreground-muted">
                  Method
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {Object.entries(localMapping).map(([placeholder, info]: [string, any]) => (
                <tr key={placeholder} className="hover:bg-background-tertiary/50">
                  <td className="px-4 py-3">
                    <code className="px-2 py-1 bg-primary/10 text-primary text-sm rounded">
                      {`{{${placeholder}}}`}
                    </code>
                  </td>
                  <td className="px-4 py-3">
                    <select
                      value={info.column || ''}
                      onChange={(e) => handleMappingChange(placeholder, e.target.value || null)}
                      className="input py-1.5"
                    >
                      <option value="">-- Not mapped --</option>
                      {columns.map((col: any) => (
                        <option key={col.name} value={col.name}>
                          {col.name}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span className={cn('font-medium', getConfidenceColor(info.confidence))}>
                      {Math.round(info.confidence * 100)}%
                    </span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <span className={cn(
                      'badge',
                      info.method === 'exact' && 'badge-success',
                      info.method === 'fuzzy' && 'badge-info',
                      info.method === 'ai' && 'bg-accent/20 text-accent',
                      info.method === 'manual' && 'bg-foreground/10 text-foreground',
                      info.method === 'unmatched' && 'badge-error',
                    )}>
                      {info.method}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Unmapped Warning */}
      {mapping.unmapped_count > 0 && (
        <div className="flex items-start space-x-3 p-4 bg-warning/10 border border-warning/20 rounded-lg">
          <AlertCircle className="w-5 h-5 text-warning flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-medium text-warning">Unmapped Placeholders</p>
            <p className="text-sm text-foreground-secondary mt-1">
              {mapping.unmapped_count} placeholder(s) are not mapped to any column. 
              These will be left empty in generated documents.
            </p>
          </div>
        </div>
      )}

      {/* Navigation */}
      <div className="flex justify-between">
        <button onClick={() => setCurrentStep(1)} className="btn-secondary">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back
        </button>
        <button onClick={handleContinue} disabled={isValidating} className="btn-primary">
          {isValidating ? 'Validating...' : 'Validate & Continue'}
          <ArrowRight className="w-4 h-4 ml-2" />
        </button>
      </div>
    </div>
  )
}

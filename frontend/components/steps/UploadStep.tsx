'use client'

import { useState } from 'react'
import { FileSpreadsheet, FileText, ArrowRight, Loader2 } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { api } from '@/lib/api'
import { FileUploader } from '@/components/FileUploader'

export function UploadStep() {
  const { job, template, excelFile, setTemplate, setExcelFile, setMapping, setCurrentStep, setLoading, setError } = useJobStore()
  const [isGeneratingMapping, setIsGeneratingMapping] = useState(false)

  if (!job) return null

  const handleTemplateUpload = async (file: File) => {
    try {
      const result = await api.uploadTemplate(job.id, file)
      setTemplate(result)
    } catch (err: any) {
      throw new Error(err.response?.data?.detail || 'Failed to upload template')
    }
  }

  const handleExcelUpload = async (file: File) => {
    try {
      const result = await api.uploadExcel(job.id, file)
      setExcelFile(result)
    } catch (err: any) {
      throw new Error(err.response?.data?.detail || 'Failed to upload Excel file')
    }
  }

  const handleContinue = async () => {
    if (!excelFile) return

    setIsGeneratingMapping(true)
    setError(null)

    try {
      const mapping = await api.generateMapping(job.id, true)
      setMapping(mapping)
      setCurrentStep(2)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate mapping')
    } finally {
      setIsGeneratingMapping(false)
    }
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold mb-2">Upload Your Files</h2>
        <p className="text-foreground-secondary">
          Start by uploading your Excel data file and optionally a Word template.
        </p>
      </div>

      {/* Upload Cards */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Template Upload */}
        <div className="card">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 bg-accent/10 rounded-lg flex items-center justify-center">
              <FileText className="w-5 h-5 text-accent" />
            </div>
            <div>
              <h3 className="font-semibold">Word Template</h3>
              <p className="text-sm text-foreground-muted">Use placeholders like {'{{field_name}}'}</p>
            </div>
          </div>

          <FileUploader
            accept={{
              'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
            }}
            onUpload={handleTemplateUpload}
            label="Template File"
            description="Upload a .docx file with {{placeholders}}"
            uploadedFile={template ? { name: template.original_filename, size: template.file_size } : null}
            isOptional={true}
          />

          {template && (
            <div className="mt-4 p-3 bg-background-tertiary rounded-lg">
              <p className="text-sm text-foreground-secondary mb-2">
                Found <span className="font-semibold text-foreground">{template.placeholder_count}</span> placeholders:
              </p>
              <div className="flex flex-wrap gap-1">
                {template.placeholders.slice(0, 5).map((p: any) => (
                  <code key={p.name} className="px-2 py-0.5 bg-primary/10 text-primary text-xs rounded">
                    {p.name}
                  </code>
                ))}
                {template.placeholder_count > 5 && (
                  <span className="text-xs text-foreground-muted">
                    +{template.placeholder_count - 5} more
                  </span>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Excel Upload */}
        <div className="card">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 bg-success/10 rounded-lg flex items-center justify-center">
              <FileSpreadsheet className="w-5 h-5 text-success" />
            </div>
            <div>
              <h3 className="font-semibold">Excel Data</h3>
              <p className="text-sm text-foreground-muted">Each row = one document</p>
            </div>
          </div>

          <FileUploader
            accept={{
              'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
              'application/vnd.ms-excel': ['.xls'],
            }}
            onUpload={handleExcelUpload}
            label="Excel File"
            description="Upload a .xlsx or .xls file (max 1,000 rows)"
            uploadedFile={excelFile ? { name: excelFile.original_filename, size: excelFile.file_size } : null}
          />

          {excelFile && (
            <div className="mt-4 p-3 bg-background-tertiary rounded-lg">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-foreground-muted">Rows</p>
                  <p className="font-semibold text-foreground">{excelFile.row_count}</p>
                </div>
                <div>
                  <p className="text-foreground-muted">Columns</p>
                  <p className="font-semibold text-foreground">{excelFile.column_count}</p>
                </div>
              </div>
              <div className="mt-3">
                <p className="text-xs text-foreground-muted mb-1">Sample columns:</p>
                <div className="flex flex-wrap gap-1">
                  {excelFile.columns.slice(0, 4).map((col: any) => (
                    <code key={col.name} className="px-2 py-0.5 bg-success/10 text-success text-xs rounded">
                      {col.name}
                    </code>
                  ))}
                  {excelFile.column_count > 4 && (
                    <span className="text-xs text-foreground-muted">
                      +{excelFile.column_count - 4} more
                    </span>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Continue Button */}
      <div className="flex justify-end">
        <button
          onClick={handleContinue}
          disabled={!excelFile || isGeneratingMapping}
          className="btn-primary"
        >
          {isGeneratingMapping ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Generating Mapping...
            </>
          ) : (
            <>
              Continue to Mapping
              <ArrowRight className="w-4 h-4 ml-2" />
            </>
          )}
        </button>
      </div>
    </div>
  )
}

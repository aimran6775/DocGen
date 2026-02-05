'use client'

import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, File, X, Check, Loader2 } from 'lucide-react'
import { cn, formatBytes } from '@/lib/utils'

interface FileUploaderProps {
  accept: Record<string, string[]>
  maxSize?: number
  onUpload: (file: File) => Promise<void>
  label: string
  description: string
  uploadedFile?: { name: string; size: number } | null
  isOptional?: boolean
}

export function FileUploader({
  accept,
  maxSize = 50 * 1024 * 1024,
  onUpload,
  label,
  description,
  uploadedFile,
  isOptional = false,
}: FileUploaderProps) {
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      if (acceptedFiles.length === 0) return

      const file = acceptedFiles[0]
      setError(null)
      setIsUploading(true)

      try {
        await onUpload(file)
      } catch (err: any) {
        setError(err.message || 'Upload failed')
      } finally {
        setIsUploading(false)
      }
    },
    [onUpload]
  )

  const { getRootProps, getInputProps, isDragActive, fileRejections } = useDropzone({
    onDrop,
    accept,
    maxSize,
    multiple: false,
    disabled: isUploading,
  })

  const rejectionError = fileRejections[0]?.errors[0]?.message

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="block text-sm font-medium text-foreground">
          {label}
          {isOptional && <span className="text-foreground-muted ml-1">(Optional)</span>}
        </label>
        {uploadedFile && (
          <span className="badge-success">
            <Check className="w-3 h-3 mr-1" />
            Uploaded
          </span>
        )}
      </div>

      {uploadedFile ? (
        <div className="flex items-center justify-between p-4 bg-background-tertiary border border-border rounded-lg">
          <div className="flex items-center space-x-3">
            <File className="w-8 h-8 text-primary" />
            <div>
              <p className="font-medium text-sm">{uploadedFile.name}</p>
              <p className="text-xs text-foreground-muted">{formatBytes(uploadedFile.size)}</p>
            </div>
          </div>
          <button
            onClick={() => {
              // Allow re-upload by clicking the dropzone again
            }}
            className="text-foreground-muted hover:text-foreground"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      ) : (
        <div
          {...getRootProps()}
          className={cn(
            'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all',
            isDragActive && 'border-primary bg-primary/5',
            !isDragActive && 'border-border hover:border-primary/50 hover:bg-background-tertiary',
            isUploading && 'opacity-50 cursor-not-allowed'
          )}
        >
          <input {...getInputProps()} />

          {isUploading ? (
            <div className="flex flex-col items-center">
              <Loader2 className="w-10 h-10 text-primary animate-spin mb-3" />
              <p className="text-foreground-secondary">Uploading...</p>
            </div>
          ) : (
            <>
              <Upload className="w-10 h-10 text-foreground-muted mx-auto mb-3" />
              <p className="text-foreground-secondary mb-1">
                {isDragActive ? 'Drop the file here' : 'Drag & drop or click to upload'}
              </p>
              <p className="text-xs text-foreground-muted">{description}</p>
            </>
          )}
        </div>
      )}

      {(error || rejectionError) && (
        <p className="text-sm text-error">{error || rejectionError}</p>
      )}
    </div>
  )
}

'use client'

import { Check } from 'lucide-react'
import { cn } from '@/lib/utils'
import { WorkflowStep } from '@/lib/store'

interface Step {
  number: WorkflowStep
  label: string
}

interface StepperProps {
  steps: Step[]
  currentStep: WorkflowStep
  onStepClick?: (step: WorkflowStep) => void
}

export function Stepper({ steps, currentStep, onStepClick }: StepperProps) {
  return (
    <div className="flex items-center justify-between">
      {steps.map((step, index) => {
        const isCompleted = step.number < currentStep
        const isCurrent = step.number === currentStep
        const isClickable = step.number <= currentStep && onStepClick

        return (
          <div key={step.number} className="flex items-center flex-1">
            {/* Step Circle */}
            <button
              onClick={() => isClickable && onStepClick(step.number)}
              disabled={!isClickable}
              className={cn(
                'flex items-center justify-center w-10 h-10 rounded-full font-medium transition-all',
                isCompleted && 'bg-success text-white',
                isCurrent && 'bg-primary text-white ring-4 ring-primary/20',
                !isCompleted && !isCurrent && 'bg-background-tertiary text-foreground-muted border border-border',
                isClickable && 'cursor-pointer hover:opacity-80'
              )}
            >
              {isCompleted ? <Check className="w-5 h-5" /> : step.number}
            </button>

            {/* Step Label */}
            <span
              className={cn(
                'ml-3 text-sm font-medium hidden sm:block',
                isCurrent && 'text-foreground',
                !isCurrent && 'text-foreground-muted'
              )}
            >
              {step.label}
            </span>

            {/* Connector Line */}
            {index < steps.length - 1 && (
              <div className="flex-1 mx-4">
                <div
                  className={cn(
                    'h-0.5 transition-colors',
                    step.number < currentStep ? 'bg-success' : 'bg-border'
                  )}
                />
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

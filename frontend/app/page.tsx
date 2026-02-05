'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { FileSpreadsheet, FileText, Sparkles, Zap, Shield, Download } from 'lucide-react'
import { useJobStore } from '@/lib/store'
import { api } from '@/lib/api'

export default function Home() {
  const router = useRouter()
  const { setJob, setCurrentStep } = useJobStore()

  const handleStart = async () => {
    try {
      // Create a new job
      const response = await api.createJob()
      setJob(response)
      setCurrentStep(1)
      router.push(`/job/${response.id}`)
    } catch (error) {
      console.error('Failed to create job:', error)
    }
  }

  return (
    <main className="min-h-screen">
      {/* Header */}
      <header className="border-b border-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-primary rounded-lg flex items-center justify-center">
                <FileText className="w-6 h-6 text-white" />
              </div>
              <span className="text-xl font-bold">DocuFlow AI</span>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center px-4 py-2 bg-primary/10 rounded-full text-primary text-sm font-medium mb-8">
            <Sparkles className="w-4 h-4 mr-2" />
            AI-Powered Document Automation
          </div>
          
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold mb-6">
            Generate Documents
            <br />
            <span className="text-primary">at Scale</span>
          </h1>
          
          <p className="text-xl text-foreground-secondary mb-10 max-w-2xl mx-auto">
            Transform your Excel data into perfectly formatted Word documents. 
            Upload once, generate thousands.
          </p>
          
          <button
            onClick={handleStart}
            className="btn-primary text-lg px-8 py-4 rounded-xl shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all"
          >
            Start Generating
            <Zap className="w-5 h-5 ml-2" />
          </button>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 px-4 sm:px-6 lg:px-8 bg-background-secondary">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-2xl font-bold text-center mb-12">How It Works</h2>
          
          <div className="grid md:grid-cols-3 gap-8">
            <FeatureCard
              icon={<FileSpreadsheet className="w-8 h-8" />}
              title="1. Upload Your Data"
              description="Upload an Excel file with your data. Each row becomes one document."
            />
            <FeatureCard
              icon={<FileText className="w-8 h-8" />}
              title="2. Map & Validate"
              description="AI automatically maps Excel columns to template placeholders. Review and validate."
            />
            <FeatureCard
              icon={<Download className="w-8 h-8" />}
              title="3. Generate & Download"
              description="Generate hundreds of documents in minutes. Download as a single ZIP file."
            />
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <BenefitCard
              icon={<Zap className="w-6 h-6 text-primary" />}
              title="Lightning Fast"
              description="Generate 1,000+ documents in under 2 minutes"
            />
            <BenefitCard
              icon={<Sparkles className="w-6 h-6 text-accent" />}
              title="AI-Powered"
              description="Smart mapping and validation with GPT-4"
            />
            <BenefitCard
              icon={<Shield className="w-6 h-6 text-success" />}
              title="Error-Free"
              description="Two-phase validation catches issues before generation"
            />
            <BenefitCard
              icon={<FileText className="w-6 h-6 text-warning" />}
              title="Perfect Formatting"
              description="Preserves your template's exact design and styling"
            />
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-foreground-muted">
          <p>© 2026 DocuFlow AI. Built for operational efficiency.</p>
        </div>
      </footer>
    </main>
  )
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="card text-center">
      <div className="w-16 h-16 bg-primary/10 rounded-2xl flex items-center justify-center mx-auto mb-4 text-primary">
        {icon}
      </div>
      <h3 className="text-lg font-semibold mb-2">{title}</h3>
      <p className="text-foreground-secondary">{description}</p>
    </div>
  )
}

function BenefitCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="p-6 rounded-xl bg-background-secondary border border-border">
      <div className="mb-3">{icon}</div>
      <h3 className="font-semibold mb-1">{title}</h3>
      <p className="text-sm text-foreground-secondary">{description}</p>
    </div>
  )
}

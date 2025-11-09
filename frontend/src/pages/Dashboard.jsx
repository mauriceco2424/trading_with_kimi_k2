import React, { useState, useEffect } from 'react'
import axios from 'axios'
import ConfigurationPanel from '../components/ConfigurationPanel'
import ProgressLogs from '../components/ProgressLogs'
import GPUMonitor from '../components/GPUMonitor'
import MetricsSummary from '../components/MetricsSummary'
import ResultsSummary from '../components/ResultsSummary'

const Dashboard = () => {
  const [gpuAvailable, setGpuAvailable] = useState(false)
  const [dbConnected, setDbConnected] = useState(false)
  const [config, setConfig] = useState({
    start_date: '2022-01-01',
    end_date: '2023-12-31',
    liquidity_threshold: 1000000,
    training_window: 90,
    optimize: true,
    workers: 10,
    gpu_acceleration: false,
  })
  const [results, setResults] = useState(null)
  const [taskId, setTaskId] = useState(null)
  const [isRunning, setIsRunning] = useState(false)

  // Fetch system health on mount
  useEffect(() => {
    fetchHealth()
  }, [])

  const fetchHealth = async () => {
    try {
      const response = await axios.get('/health')
      setGpuAvailable(response.data.gpu_available)
      setDbConnected(response.data.database_connected)
    } catch (error) {
      console.error('Failed to fetch health:', error)
    }
  }

  // Poll for backtest results
  useEffect(() => {
    if (!taskId || !isRunning) return

    const pollInterval = setInterval(async () => {
      try {
        const response = await axios.get(`/api/backtest/${taskId}`)
        const data = response.data

        if (data.status === 'completed') {
          setResults(data.results)
          setIsRunning(false)
          clearInterval(pollInterval)
        } else if (data.status === 'failed') {
          console.error('Backtest failed:', data.error)
          setIsRunning(false)
          clearInterval(pollInterval)
        }
      } catch (error) {
        console.error('Failed to poll status:', error)
      }
    }, 2000)

    return () => clearInterval(pollInterval)
  }, [taskId, isRunning])

  const runBacktest = async () => {
    try {
      setIsRunning(true)
      setResults(null)
      const response = await axios.post('/api/backtest', config)
      setTaskId(response.data.task_id)
    } catch (error) {
      console.error('Failed to start backtest:', error)
      setIsRunning(false)
    }
  }

  const runValidation = async () => {
    try {
      const response = await axios.get('/api/validate')
      alert(response.data.all_passed ? 'All validations passed ✅' : 'Some validations failed ❌')
    } catch (error) {
      console.error('Failed to run validation:', error)
    }
  }

  return (
    <div className="min-h-screen p-4 md:p-8">
      {/* Header */}
      <header className="mb-8">
        <h1 className="header-text text-4xl md:text-5xl font-bold mb-2">
          🧪 Alchemist Trading Lab
        </h1>
        <p className="text-gray-400 text-lg">
          GPU-Accelerated Strategy Optimizer v3.0.1
        </p>
        <div className="flex gap-4 mt-4">
          <GPUMonitor available={gpuAvailable} />
          <div className={`status-indicator ${dbConnected ? 'status-running' : 'status-error'}`}>
            <span className={dbConnected ? 'pulse' : ''}>●</span>
            Database {dbConnected ? 'Connected' : 'Disconnected'}
          </div>
        </div>
      </header>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Configuration */}
        <div className="lg:col-span-1 space-y-6">
          <ConfigurationPanel
            config={config}
            onChange={setConfig}
            onRunBacktest={runBacktest}
            onRunValidation={runValidation}
            isRunning={isRunning}
            gpuAvailable={gpuAvailable}
          />
        </div>

        {/* Middle Column - Progress & Logs */}
        <div className="lg:col-span-1 space-y-6">
          <ProgressLogs taskId={taskId} />
        </div>

        {/* Right Column - Results */}
        <div className="lg:col-span-1 space-y-6">
          {results ? (
            <>
              <ResultsSummary results={results} />
              <MetricsSummary results={results} />
            </>
          ) : (
            <div className="glass-card text-center py-12">
              <p className="text-gray-400 text-lg">
                {isRunning ? '⏳ Backtest running...' : '🎯 Configure and run a backtest to see results'}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard

import React from 'react'

const ResultsSummary = ({ results }) => {
  if (!results) return null

  return (
    <div className="glass-card">
      <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
        🎯 Results Summary
      </h2>

      <div className="space-y-4">
        <div className="flex justify-between items-center">
          <span className="text-gray-400">Final RAPF:</span>
          <span className="data-text text-2xl">{results.final_rapf?.toFixed(3) || 'N/A'}</span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-400">Out-of-Sample RAPF:</span>
          <span className="text-xl font-mono text-cyan-400">
            {results.out_of_sample_rapf?.toFixed(3) || 'N/A'}
          </span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-400">Total Trades:</span>
          <span className="text-xl font-mono text-cyan-400">
            {results.total_trades_simulated?.toLocaleString() || 'N/A'}
          </span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-400">Convergence Iterations:</span>
          <span className="text-xl font-mono text-cyan-400">
            {results.convergence_iterations || 'N/A'}
          </span>
        </div>

        <div className="flex justify-between items-center">
          <span className="text-gray-400">GPU Acceleration:</span>
          <span className="text-xl font-mono text-cyan-400">
            {results.gpu_acceleration ? '✓ Yes' : '✗ No'}
          </span>
        </div>
      </div>
    </div>
  )
}

export default ResultsSummary

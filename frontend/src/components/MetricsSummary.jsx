import React from 'react'

const MetricsSummary = ({ results }) => {
  if (!results) return null

  const metrics = [
    {
      label: 'Sharpe Ratio',
      value: results.sharpe_ratio?.toFixed(2),
      threshold: { good: 2.0, warning: 1.0 },
    },
    {
      label: 'Sortino Ratio',
      value: results.sortino_ratio?.toFixed(2),
      threshold: { good: 2.5, warning: 1.5 },
    },
    {
      label: 'Monte Carlo VaR 95%',
      value: results.monte_carlo_var_95?.toFixed(1) + '%',
      threshold: { good: 15, warning: 25, inverse: true },
    },
    {
      label: 'Parameter Robustness',
      value: (results.parameter_robustness_score * 100)?.toFixed(1) + '%',
      threshold: { good: 80, warning: 60 },
    },
    {
      label: 'Regime Robustness',
      value: (results.regime_scores?.overall_robustness * 100)?.toFixed(1) + '%',
      threshold: { good: 70, warning: 50 },
    },
  ]

  const getColor = (value, threshold) => {
    if (!threshold || value === undefined) return 'text-gray-400'

    const numValue = parseFloat(value)
    if (isNaN(numValue)) return 'text-gray-400'

    if (threshold.inverse) {
      // Lower is better (e.g., drawdown)
      return numValue <= threshold.good
        ? 'text-green-400'
        : numValue <= threshold.warning
        ? 'text-yellow-400'
        : 'text-red-400'
    } else {
      // Higher is better
      return numValue >= threshold.good
        ? 'text-green-400'
        : numValue >= threshold.warning
        ? 'text-yellow-400'
        : 'text-red-400'
    }
  }

  return (
    <div className="glass-card">
      <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
        📈 Performance Metrics
      </h2>

      <div className="grid grid-cols-2 gap-4">
        {metrics.map((metric, index) => (
          <div key={index} className="metric-card">
            <div className="metric-label">{metric.label}</div>
            <div className={`text-2xl font-bold font-mono ${getColor(metric.value, metric.threshold)}`}>
              {metric.value || 'N/A'}
            </div>
          </div>
        ))}
      </div>

      {results.regime_scores && (
        <div className="mt-6">
          <h3 className="text-lg font-semibold mb-3 text-gray-300">Regime Analysis</h3>
          <div className="grid grid-cols-3 gap-3">
            <div className="metric-card">
              <div className="metric-label">Bull</div>
              <div className="text-xl font-bold font-mono text-green-400">
                {results.regime_scores.bull?.toFixed(2) || 'N/A'}
              </div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Bear</div>
              <div className="text-xl font-bold font-mono text-red-400">
                {results.regime_scores.bear?.toFixed(2) || 'N/A'}
              </div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Sideways</div>
              <div className="text-xl font-bold font-mono text-yellow-400">
                {results.regime_scores.sideways?.toFixed(2) || 'N/A'}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default MetricsSummary

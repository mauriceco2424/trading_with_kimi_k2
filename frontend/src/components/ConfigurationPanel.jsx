import React from 'react'

const ConfigurationPanel = ({ config, onChange, onRunBacktest, onRunValidation, isRunning, gpuAvailable }) => {
  const handleChange = (key, value) => {
    onChange({ ...config, [key]: value })
  }

  return (
    <div className="glass-card">
      <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
        ⚙️ Configuration
      </h2>

      <div className="space-y-4">
        {/* Date Range */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Start Date
          </label>
          <input
            type="date"
            value={config.start_date}
            onChange={(e) => handleChange('start_date', e.target.value)}
            className="input-field w-full"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            End Date
          </label>
          <input
            type="date"
            value={config.end_date}
            onChange={(e) => handleChange('end_date', e.target.value)}
            className="input-field w-full"
          />
        </div>

        {/* Liquidity Threshold */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Liquidity Threshold: ${(config.liquidity_threshold / 1000000).toFixed(1)}M
          </label>
          <input
            type="range"
            min="100000"
            max="10000000"
            step="100000"
            value={config.liquidity_threshold}
            onChange={(e) => handleChange('liquidity_threshold', Number(e.target.value))}
            className="w-full"
          />
        </div>

        {/* Training Window */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Training Window: {config.training_window} days
          </label>
          <input
            type="range"
            min="30"
            max="180"
            step="10"
            value={config.training_window}
            onChange={(e) => handleChange('training_window', Number(e.target.value))}
            className="w-full"
          />
        </div>

        {/* Workers */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Parallel Workers: {config.workers}
          </label>
          <input
            type="range"
            min="1"
            max="20"
            step="1"
            value={config.workers}
            onChange={(e) => handleChange('workers', Number(e.target.value))}
            className="w-full"
          />
        </div>

        {/* Checkboxes */}
        <div className="space-y-2">
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={config.optimize}
              onChange={(e) => handleChange('optimize', e.target.checked)}
              className="w-4 h-4"
            />
            <span className="text-sm text-gray-300">Run CMA-ES Optimization</span>
          </label>

          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={config.gpu_acceleration}
              onChange={(e) => handleChange('gpu_acceleration', e.target.checked)}
              className="w-4 h-4"
              disabled={!gpuAvailable}
            />
            <span className="text-sm text-gray-300">
              GPU Acceleration {!gpuAvailable && '(Not Available)'}
            </span>
          </label>
        </div>

        {/* Action Buttons */}
        <div className="space-y-3 pt-4">
          <button
            onClick={onRunBacktest}
            disabled={isRunning}
            className="neon-button w-full py-3 text-lg font-semibold"
          >
            {isRunning ? '⏳ Running...' : '🚀 Run Backtest'}
          </button>

          <button
            onClick={onRunValidation}
            className="w-full py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition"
          >
            ✓ Run Validation Suite
          </button>
        </div>
      </div>
    </div>
  )
}

export default ConfigurationPanel

import React from 'react'

const GPUMonitor = ({ available }) => {
  return (
    <div className={`status-indicator ${available ? 'status-running' : 'status-stopped'}`}>
      <span className={available ? 'pulse' : ''}>●</span>
      GPU {available ? 'Available' : 'Not Available'}
    </div>
  )
}

export default GPUMonitor

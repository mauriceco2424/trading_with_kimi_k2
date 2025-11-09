import React, { useState, useEffect, useRef } from 'react'

const ProgressLogs = ({ taskId }) => {
  const [logs, setLogs] = useState([])
  const [connected, setConnected] = useState(false)
  const logsEndRef = useRef(null)
  const wsRef = useRef(null)

  useEffect(() => {
    // Connect to WebSocket
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.hostname}:8000/ws/logs`

    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      addLog('✓ Connected to log stream', 'success')
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'log') {
          addLog(data.message, 'info')
        } else if (data.type === 'connected') {
          addLog(data.message, 'success')
        }
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error)
      }
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      addLog('✗ WebSocket connection error', 'error')
      setConnected(false)
    }

    ws.onclose = () => {
      setConnected(false)
      addLog('✗ Disconnected from log stream', 'warning')
    }

    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close()
      }
    }
  }, [])

  // Auto-scroll to bottom when new logs arrive
  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  const addLog = (message, type = 'info') => {
    const timestamp = new Date().toLocaleTimeString()
    setLogs((prev) => [...prev.slice(-100), { timestamp, message, type }])
  }

  const getLogColor = (type) => {
    switch (type) {
      case 'success':
        return 'text-green-400'
      case 'error':
        return 'text-red-400'
      case 'warning':
        return 'text-yellow-400'
      default:
        return 'text-gray-300'
    }
  }

  return (
    <div className="glass-card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-2xl font-bold flex items-center gap-2">
          📊 Progress Logs
        </h2>
        <div className={`status-indicator ${connected ? 'status-running' : 'status-stopped'}`}>
          <span className={connected ? 'pulse' : ''}>●</span>
          {connected ? 'Connected' : 'Disconnected'}
        </div>
      </div>

      <div className="log-stream">
        {logs.length === 0 ? (
          <p className="text-gray-500 italic">Waiting for logs...</p>
        ) : (
          logs.map((log, index) => (
            <div key={index} className="mb-1">
              <span className="text-gray-500">[{log.timestamp}]</span>{' '}
              <span className={getLogColor(log.type)}>{log.message}</span>
            </div>
          ))
        )}
        <div ref={logsEndRef} />
      </div>

      {taskId && (
        <div className="mt-4 text-sm text-gray-400">
          Current Task: <span className="text-cyan-400 font-mono">{taskId}</span>
        </div>
      )}
    </div>
  )
}

export default ProgressLogs

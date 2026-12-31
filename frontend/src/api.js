const BASE = ''

export async function getConfig() {
  const r = await fetch(`${BASE}/api/config`)
  return r.json()
}

export async function getScenarios(version) {
  const r = await fetch(`${BASE}/api/scenarios?version=${version}`)
  return r.json()
}

export async function startSession(version, scenarioId) {
  const r = await fetch(`${BASE}/api/session/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ version, scenario_id: scenarioId }),
  })
  return r.json()
}

export async function synthesizeTTS(text, version) {
  try {
    const r = await fetch(`${BASE}/api/tts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, version }),
    })
    const data = await r.json()
    return data.audio || null
  } catch {
    return null
  }
}

/** 以 SSE 流式发送一轮，逐事件回调 */
export async function sendTurn({ sessionId, audioBlob, mimeType, freeText, turnIndex, onEvent }) {
  const form = new FormData()
  form.append('session_id', sessionId)
  form.append('turn_index', String(turnIndex))
  if (audioBlob) {
    const buf = await audioBlob.arrayBuffer()
    form.append('audio', arrayBufferToBase64(buf))
    form.append('mime_type', mimeType || audioBlob.type || 'audio/webm')
  }
  if (freeText) form.append('free_text', freeText)

  const resp = await fetch(`${BASE}/api/turn`, { method: 'POST', body: form })
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`)

  const reader = resp.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    let idx
    while ((idx = buffer.indexOf('\n\n')) !== -1) {
      const chunk = buffer.slice(0, idx)
      buffer = buffer.slice(idx + 2)
      const lines = chunk.split('\n')
      const eventLine = lines.find((l) => l.startsWith('event:'))
      const dataLine = lines.find((l) => l.startsWith('data:'))
      if (eventLine && dataLine) {
        const event = eventLine.slice(6).trim()
        const data = JSON.parse(dataLine.slice(5).trim())
        onEvent(event, data)
      }
    }
  }
}

export function arrayBufferToBase64(buffer) {
  let binary = ''
  const bytes = new Uint8Array(buffer)
  const chunk = 0x8000
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode(...bytes.subarray(i, i + chunk))
  }
  return btoa(binary)
}

import React, { useState, useEffect, useRef, useCallback } from 'react'
import ReviewCard from './components/ReviewCard.jsx'
import * as api from './api.js'

function pickMime() {
  const candidates = ['audio/webm;codecs=opus', 'audio/webm', 'audio/ogg;codecs=opus', 'audio/mp4']
  for (const m of candidates) {
    if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m
  }
  return ''
}

export default function App() {
  const [version, setVersion] = useState('adult')
  const [config, setConfig] = useState(null)
  const [scenarios, setScenarios] = useState([])
  const [scenarioId, setScenarioId] = useState('')
  const [session, setSession] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [recording, setRecording] = useState(false)
  const [status, setStatus] = useState('')
  const [progress, setProgress] = useState('')

  const recorderRef = useRef(null)
  const chunksRef = useRef([])
  const chatRef = useRef(null)
  const turnIndexRef = useRef(0)

  const speak = useCallback(async (text, ver) => {
    if (!text) return
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel()
      const u = new SpeechSynthesisUtterance(text)
      u.lang = 'en-GB'
      u.rate = ver === 'kids' ? 0.82 : 0.95
      const voices = window.speechSynthesis.getVoices()
      const gb = voices.find((v) => /en-GB/i.test(v.lang))
      if (gb) u.voice = gb
      window.speechSynthesis.speak(u)
    }
  }, [])

  const playAudioOrTTS = useCallback(async (audioB64, text, ver) => {
    if (audioB64) {
      try {
        const audio = new Audio(`data:audio/mp3;base64,${audioB64}`)
        await audio.play()
        return
      } catch { /* fall through */ }
    }
    const remote = await api.synthesizeTTS(text, ver)
    if (remote) {
      try {
        await new Audio(`data:audio/mp3;base64,${remote}`).play()
        return
      } catch { /* fall through */ }
    }
    speak(text, ver)
  }, [speak])

  const initSession = useCallback(async (ver, sid) => {
    setBusy(true)
    setStatus('准备场景…')
    try {
      const s = await api.startSession(ver, sid)
      setSession(s)
      setScenarioId(s.scenario.id)
      turnIndexRef.current = 0
      setMessages([
        {
          role: 'ai',
          text: s.ai_prompt,
          hint: s.hint,
          play: () => playAudioOrTTS(s.ai_audio, s.ai_prompt, ver),
        },
      ])
      setProgress(`第 1 / ${s.scenario.total_steps} 步 · ${s.scenario.title}`)
      if (s.ai_prompt) playAudioOrTTS(s.ai_audio, s.ai_prompt, ver)
      setStatus('')
    } catch (e) {
      setStatus('连接服务失败，请确认后端已启动')
    } finally {
      setBusy(false)
    }
  }, [playAudioOrTTS])

  useEffect(() => {
    api.getConfig().then((cfg) => {
      setConfig(cfg)
      return api.getScenarios(version)
    }).then((res) => {
      setScenarios(res.scenarios)
      return initSession(version, res.scenarios[0]?.id)
    }).catch(() => setStatus('连接服务失败，请确认后端已启动'))
  }, [])

  useEffect(() => {
    if (chatRef.current) chatRef.current.scrollTop = chatRef.current.scrollHeight
  }, [messages, busy])

  const handleVersion = async (ver) => {
    if (ver === version) return
    setVersion(ver)
    document.documentElement.setAttribute('data-version', ver)
    const res = await api.getScenarios(ver)
    setScenarios(res.scenarios)
    initSession(ver, res.scenarios[0]?.id)
  }

  const handleScenario = (sid) => {
    if (sid === scenarioId) return
    initSession(version, sid)
  }

  const runTurn = async ({ audioBlob, mimeType, freeText }) => {
    if (!session || busy) return
    setBusy(true)
    setStatus('正在听你说…')
    let transcriptSeen = false

    try {
      await api.sendTurn({
        sessionId: session.session_id,
        audioBlob,
        mimeType,
        freeText,
        turnIndex: turnIndexRef.current++,
        onEvent: (event, data) => {
          if (event === 'transcript') {
            transcriptSeen = true
            setStatus('已转写，正在逐句复盘…')
            setMessages((prev) => [
              ...prev,
              { role: 'user', text: data.transcript },
            ])
          } else if (event === 'review') {
            setStatus('')
            setMessages((prev) => [
              ...prev,
              { role: 'review', review: data.review },
            ])
          } else if (event === 'audio') {
            playAudioOrTTS(data.audio, data.ai_reply, version)
          } else if (event === 'done') {
            if (data.next_prompt) {
              setMessages((prev) => [
                ...prev,
                {
                  role: 'ai',
                  text: data.next_prompt,
                  hint: data.hint,
                  play: () => playAudioOrTTS(null, data.next_prompt, version),
                },
              ])
            }
            if (data.mode === 'free') {
              setProgress('主线完成 · 自由对话中')
            } else if (data.total_steps) {
              setProgress(`第 ${data.step + 1} / ${data.total_steps} 步`)
            }
          }
        },
      })
      if (!transcriptSeen) setStatus('没听清，再试一次？')
    } catch (e) {
      setStatus('处理失败，请重试')
    } finally {
      setBusy(false)
    }
  }

  const startRecording = async () => {
    if (busy || recording) return
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setStatus('当前浏览器不支持录音，可直接输入文字练习')
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const mimeType = pickMime()
      const rec = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream)
      chunksRef.current = []
      rec.ondataavailable = (e) => { if (e.data.size) chunksRef.current.push(e.data) }
      rec.onstop = () => {
        stream.getTracks().forEach((t) => t.stop())
        const blob = new Blob(chunksRef.current, { type: rec.mimeType || mimeType || 'audio/webm' })
        runTurn({ audioBlob: blob, mimeType: rec.mimeType })
      }
      recorderRef.current = rec
      rec.start()
      setRecording(true)
      setStatus('正在录音，点停止发送…')
    } catch {
      setStatus('无法访问麦克风，可直接输入文字练习')
    }
  }

  const stopRecording = () => {
    if (recorderRef.current && recording) {
      recorderRef.current.stop()
      setRecording(false)
    }
  }

  const sendText = () => {
    const t = input.trim()
    if (!t || busy) return
    setInput('')
    runTurn({ freeText: t })
  }

  const demoSamples = config?.samples?.[version] || []

  return (
    <div className="app" data-version={version}>
      <div className="topbar">
        <div className="brand-row">
          <div className="brand">
            英音口语教练
            <small>{config?.versions?.find((v) => v.key === version)?.label || 'British English Speaking'} · en-GB</small>
          </div>
          <span className={`badge-demo ${config?.services?.demo_mode ? '' : 'badge-live'}`}>
            {config?.services?.demo_mode ? '演示模式' : '实时服务'}
          </span>
        </div>
        <div className="version-switch">
          {(config?.versions || []).map((v) => (
            <button key={v.key} className={version === v.key ? 'active' : ''}
              onClick={() => handleVersion(v.key)}>{v.label}</button>
          ))}
        </div>
      </div>

      <div className="scenario-bar">
        {scenarios.map((s) => (
          <button key={s.id} className={`scenario-chip ${scenarioId === s.id ? 'active' : ''}`}
            onClick={() => handleScenario(s.id)}>{s.title}</button>
        ))}
      </div>

      <div className="chat" ref={chatRef}>
        {progress && <div className="progress"><span>{progress}</span></div>}
        {messages.map((m, i) => {
          if (m.role === 'review') {
            return <ReviewCard key={i} review={m.review} version={version} />
          }
          return (
            <div className={`msg-row ${m.role}`} key={i}>
              <div className="bubble">
                {m.text}
                {m.role === 'ai' && m.play && (
                  <div><button className="play-btn" onClick={m.play}>▶ 听英音</button></div>
                )}
              </div>
              {m.hint && <div className="hint-box">提示：{m.hint}</div>}
            </div>
          )
        })}
        {busy && <div className="progress"><span className="loading">{status || '处理中…'}</span></div>}
      </div>

      <div className="composer">
        {config?.services?.demo_mode && demoSamples.length > 0 && (
          <div className="sample-row">
            {demoSamples.map((s, i) => (
              <button key={i} className="sample-chip" disabled={busy}
                onClick={() => runTurn({ freeText: s.text })}>{s.label}：{s.text}</button>
            ))}
          </div>
        )}
        <div className="main-row">
          <input className="text-input" value={input} placeholder="输入英文或点麦克风说…"
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && sendText()} />
          <button className={`mic-btn ${recording ? 'recording' : ''}`}
            disabled={busy && !recording}
            onClick={recording ? stopRecording : startRecording}
            title={recording ? '停止并发送' : '开始录音'}>
            {recording
              ? <svg width="20" height="20" viewBox="0 0 20 20"><rect x="4" y="4" width="12" height="12" rx="2" fill="#fff"/></svg>
              : <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round">
                  <rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><path d="M12 17v4"/>
                </svg>}
          </button>
          {input.trim() && <button className="send-btn" onClick={sendText} disabled={busy}>发送</button>}
        </div>
        <div className="status-line">{status}</div>
      </div>
    </div>
  )
}

import React, { useState } from 'react'

function highlightErrors(transcript, errors) {
  const fragments = (errors || [])
    .map((e) => e.fragment)
    .filter((f) => f && transcript.includes(f))
  if (!fragments.length) return transcript
  const parts = [transcript]
  fragments.forEach((frag) => {
    const next = []
    parts.forEach((part) => {
      if (typeof part === 'string' && part.includes(frag)) {
        const seg = part.split(frag)
        seg.forEach((s, i) => {
          if (s) next.push(s)
          if (i < seg.length - 1) next.push(<mark key={frag + i}>{frag}</mark>)
        })
      } else {
        next.push(part)
      }
    })
    parts.length = 0
    parts.push(...next)
  })
  return parts
}

export default function ReviewCard({ review, version }) {
  const [showPron, setShowPron] = useState(false)
  const p = review.pronunciation || {}
  const score = p.score != null ? Math.round(p.score) : null
  const words = p.words || []

  return (
    <div className="review-card">
      <div className="review-head">
        <div className="review-title">逐句复盘</div>
        {score != null && (
          <span className="pron-badge">英音 {score} 分</span>
        )}
      </div>

      <div className="review-label">你说的</div>
      <div className="sentence">{highlightErrors(review.transcript, review.errors)}</div>

      {review.praise && (
        <>
          <div className="review-label">鼓励</div>
          <div className="praise">{review.praise}</div>
        </>
      )}

      {review.errors && review.errors.length > 0 && (
        <>
          <div className="review-label">哪里说错了</div>
          {review.errors.map((e, i) => (
            <div className="err-item" key={i}>
              <span className="err-type">{e.type}</span>
              <span className="err-frag">{e.fragment}</span>
              <span className="err-arrow">→</span>
              <span className="err-fix">{e.suggestion}</span>
              <div className="err-exp">{e.explanation}</div>
            </div>
          ))}
        </>
      )}

      {review.corrected && review.corrected !== review.transcript && (
        <>
          <div className="review-label">纠正后的句子</div>
          <div className="sentence corrected">{review.corrected}</div>
        </>
      )}

      {review.better && (
        <>
          <div className="review-label">{version === 'kids' ? '' : '更地道的商务表达'}</div>
          <div className="sentence better">{review.better}</div>
        </>
      )}

      {words.length > 0 && (
        <>
          <button className="toggle-pron" onClick={() => setShowPron(!showPron)}>
            {showPron ? '收起发音细节 ▲' : `发音待改进：${words.length} 处 ▼`}
          </button>
          {showPron && (
            <div className="pron-detail">
              {words.map((w, i) => (
                <div className="pron-word" key={i}>
                  <b>{w.word}</b>
                  <span className="low">{Math.round(w.score)} 分</span>
                  {w.note && <span>{w.note}</span>}
                  {w.phonemes && w.phonemes.length > 0 && (
                    <span>
                      音素 {w.phonemes.map((ph) => `${ph.phoneme}(${Math.round(ph.score)})`).join(' ')}
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  )
}

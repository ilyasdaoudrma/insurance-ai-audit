import '@fontsource-variable/encode-sans/wdth.css'
import './styles.css'
import { MotionConfig } from 'motion/react'
import { lazy, StrictMode, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, Navigate, Route, Routes } from 'react-router'
import { Squelette } from './ui'

// GSAP ne sert qu'à l'accueil : chaque écran charge seulement son code.
const Accueil = lazy(() => import('./pages/Accueil').then((m) => ({ default: m.Accueil })))
const Atelier = lazy(() => import('./pages/Atelier').then((m) => ({ default: m.Atelier })))

function Introuvable() {
  return <main className="page introuvable"><h1>Cette page n'existe pas.</h1><Link className="bouton" to="/">Revenir à l'accueil</Link></main>
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <MotionConfig reducedMotion="user">
      <BrowserRouter>
        <Suspense fallback={<div className="page"><Squelette lignes={9} /></div>}>
        <Routes>
          <Route path="/" element={<Accueil />} />
          <Route path="/audits/:nom" element={<Navigate to="recenser" replace relative="path" />} />
          <Route path="/audits/:nom/:etape" element={<Atelier />} />
          <Route path="*" element={<Introuvable />} />
        </Routes>
        </Suspense>
      </BrowserRouter>
    </MotionConfig>
  </StrictMode>,
)

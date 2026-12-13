import { installClipboardHandler } from './utils/clipboard'
import ThemedTooltips from './components/common/ThemedTooltips'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

installClipboardHandler()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
    <ThemedTooltips />
  </StrictMode>,
)

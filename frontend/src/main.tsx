import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {/* BrowserRouter liga o React Router ao endereço da barra do navegador. */}
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)

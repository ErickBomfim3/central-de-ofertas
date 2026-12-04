import { Route, Routes } from 'react-router'

import Configuracoes from './pages/Configuracoes'
import Dashboard from './pages/Dashboard'
import Enviados from './pages/Enviados'
import Estatisticas from './pages/Estatisticas'
import Login from './pages/Login'
import NaoEncontrada from './pages/NaoEncontrada'
import Pendentes from './pages/Pendentes'
import Recusados from './pages/Recusados'

// Lista de rotas do painel: cada endereço (path) mostra uma página (element).
function App() {
  return (
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="/pendentes" element={<Pendentes />} />
      <Route path="/enviados" element={<Enviados />} />
      <Route path="/recusados" element={<Recusados />} />
      <Route path="/estatisticas" element={<Estatisticas />} />
      <Route path="/configuracoes" element={<Configuracoes />} />
      <Route path="/login" element={<Login />} />
      {/* "*" pega qualquer endereço que não bateu com os de cima. */}
      <Route path="*" element={<NaoEncontrada />} />
    </Routes>
  )
}

export default App

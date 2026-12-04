import { Link } from 'react-router'

// Mostrada quando o endereço digitado não corresponde a nenhuma página.
function NaoEncontrada() {
  return (
    <section className="p-8">
      <h1 className="text-2xl font-bold text-slate-800">Página não encontrada</h1>
      <p className="mt-2 text-slate-500">
        Este endereço não existe.{' '}
        <Link to="/" className="text-blue-600 underline">
          Voltar ao Dashboard
        </Link>
      </p>
    </section>
  )
}

export default NaoEncontrada

"""Rotas de login do painel: entrar, sair e "estou logado?".

Quando a senha confere, guardamos {"logado": True} na sessão. A sessão é um
cookie assinado com o SESSION_SECRET (veja app/main.py): o navegador guarda o
cookie e o devolve em cada pedido, e o backend confere a assinatura. Se
alguém alterar o cookie, a assinatura deixa de bater e ele é ignorado.
"""

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel

from app.auth.dependencias import esta_logado
from app.auth.limite import limite_de_login
from app.auth.senha import verificar_senha
from app.config import settings

router = APIRouter(prefix="/api/auth", tags=["login"])


class DadosDeLogin(BaseModel):
    senha: str


class EstadoDoLogin(BaseModel):
    logado: bool


def _ip_de(request: Request) -> str:
    return request.client.host if request.client else "desconhecido"


@router.post("/login")
def login(dados: DadosDeLogin, request: Request) -> EstadoDoLogin:
    ip = _ip_de(request)

    # 1) Muitas tentativas erradas? Recusa sem nem conferir a senha.
    if limite_de_login.esta_bloqueado(ip):
        espera = limite_de_login.segundos_ate_liberar(ip)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Muitas tentativas erradas. Tente de novo em {espera // 60 + 1} minuto(s).",
            headers={"Retry-After": str(espera)},
        )

    # 2) Confere a senha com o hash do .env.
    hash_guardado = settings.admin_password_hash.get_secret_value()
    if not verificar_senha(dados.senha, hash_guardado):
        limite_de_login.registrar_falha(ip)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Senha incorreta.")

    # 3) Senha certa: zera as falhas e começa uma sessão nova.
    limite_de_login.limpar(ip)
    request.session.clear()
    request.session["logado"] = True
    return EstadoDoLogin(logado=True)


@router.post("/logout")
def logout(request: Request) -> EstadoDoLogin:
    # Esvaziar a sessão faz o backend mandar o navegador apagar o cookie.
    request.session.clear()
    return EstadoDoLogin(logado=False)


@router.get("/me")
def me(request: Request) -> EstadoDoLogin:
    """Diz se quem fez o pedido está logado. O frontend usa ao abrir o painel."""
    return EstadoDoLogin(logado=esta_logado(request))

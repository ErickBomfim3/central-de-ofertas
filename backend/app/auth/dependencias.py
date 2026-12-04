"""Proteção das rotas administrativas.

No FastAPI, uma "dependência" é uma função que roda antes da rota. Se ela
levantar um erro, a rota nem chega a rodar. Usamos isso para exigir login:

    @router.get("/api/alguma-coisa", dependencies=[Depends(exigir_login)])

ou, para proteger todas as rotas de um grupo de uma vez:

    router = APIRouter(prefix="/api/ofertas", dependencies=[Depends(exigir_login)])
"""

from fastapi import HTTPException, Request, status


def esta_logado(request: Request) -> bool:
    return request.session.get("logado") is True


def exigir_login(request: Request) -> None:
    """Deixa a rota rodar só se houver uma sessão de login válida."""
    if not esta_logado(request):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Faça login para continuar.",
        )

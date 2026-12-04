"""Ponto de entrada do backend da Central de Ofertas.

Aqui criamos a aplicação FastAPI, ligamos as sessões (usadas pelo login do
painel) e registramos as rotas.
"""

import logging
import secrets

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app.api import auth
from app.config import settings

logger = logging.getLogger(__name__)

app = FastAPI(title=settings.app_name)

# Chave que assina o cookie de sessão. Se o .env não tiver SESSION_SECRET,
# usamos uma chave aleatória temporária: funciona, mas todo mundo é
# deslogado quando o servidor reinicia. Nunca usamos uma chave vazia ou fixa.
chave_da_sessao = settings.session_secret.get_secret_value()
if not chave_da_sessao:
    logger.warning("SESSION_SECRET não definido no .env; usando uma chave temporária.")
    chave_da_sessao = secrets.token_urlsafe(32)

# O SessionMiddleware guarda a sessão num cookie assinado. Por padrão o cookie
# é HttpOnly: o JavaScript da página não consegue lê-lo.
app.add_middleware(
    SessionMiddleware,
    secret_key=chave_da_sessao,
    session_cookie="sessao_painel",
    max_age=settings.session_max_age_horas * 60 * 60,
    same_site="lax",  # o navegador não manda o cookie em pedidos vindos de outros sites
    https_only=settings.cookie_somente_https,
)

app.include_router(auth.router)


@app.get("/health")
def health() -> dict[str, str]:
    """Responde se o servidor está funcionando."""
    return {"status": "ok"}

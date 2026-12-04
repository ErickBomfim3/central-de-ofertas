"""Testes da proteção das rotas administrativas."""

import re

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from starlette.middleware.sessions import SessionMiddleware

from app.api import auth
from app.auth.dependencias import exigir_login
from app.main import app
from tests.conftest import SENHA_DE_TESTE

# Rotas que precisam funcionar sem login: entrar, sair, "estou logado?" e /health.
ROTAS_PUBLICAS = {"/api/auth/login", "/api/auth/logout", "/api/auth/me"}


def criar_app_de_teste() -> FastAPI:
    """Um app pequeno, só para o teste, com uma rota protegida de exemplo.

    Ainda não existem rotas administrativas de verdade (elas chegam na
    Fase 3). Este app monta a mesma sessão e o mesmo login do app real.
    """
    app_de_teste = FastAPI()
    app_de_teste.add_middleware(SessionMiddleware, secret_key="chave-so-para-teste")
    app_de_teste.include_router(auth.router)

    @app_de_teste.get("/api/exemplo-protegido", dependencies=[Depends(exigir_login)])
    def exemplo() -> dict[str, str]:
        return {"mensagem": "só para quem está logado"}

    return app_de_teste


def test_rota_protegida_recusa_quem_nao_esta_logado():
    client = TestClient(criar_app_de_teste())

    resposta = client.get("/api/exemplo-protegido")

    assert resposta.status_code == 401
    assert resposta.json() == {"detail": "Faça login para continuar."}


def test_rota_protegida_aceita_quem_esta_logado():
    client = TestClient(criar_app_de_teste())
    client.post("/api/auth/login", json={"senha": SENHA_DE_TESTE})

    resposta = client.get("/api/exemplo-protegido")

    assert resposta.status_code == 200


def test_rota_protegida_volta_a_recusar_depois_do_logout():
    client = TestClient(criar_app_de_teste())
    client.post("/api/auth/login", json={"senha": SENHA_DE_TESTE})
    client.post("/api/auth/logout")

    assert client.get("/api/exemplo-protegido").status_code == 401


def test_toda_rota_da_api_no_app_real_exige_login(client):
    # "Rede de segurança": quando criarmos novas rotas em /api, este teste
    # falha se alguma delas esquecer de exigir login. Ele pega a lista de
    # rotas da documentação automática (OpenAPI) e chama cada uma sem login.
    rotas = app.openapi()["paths"]
    sem_protecao = []
    for caminho, metodos in rotas.items():
        if not caminho.startswith("/api/") or caminho in ROTAS_PUBLICAS:
            continue
        # Troca parâmetros como {id} por um valor qualquer.
        url = re.sub(r"\{[^}]+\}", "1", caminho)
        for metodo in metodos:
            resposta = client.request(metodo.upper(), url)
            if resposta.status_code != 401:
                sem_protecao.append(f"{metodo.upper()} {caminho}")

    assert sem_protecao == []


def test_rede_de_seguranca_enxerga_as_rotas_de_login():
    # Garante que a lista do OpenAPI inclui as rotas dos grupos (routers).
    # Se um dia ela vier vazia, o teste acima passaria sem conferir nada.
    assert ROTAS_PUBLICAS <= set(app.openapi()["paths"])

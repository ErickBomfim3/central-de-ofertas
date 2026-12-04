"""Testes das rotas de login: /api/auth/login, /logout e /me."""

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.auth.limite import MAX_TENTATIVAS
from app.config import settings
from app.main import app
from tests.conftest import SENHA_DE_TESTE


def entrar(client, senha=SENHA_DE_TESTE):
    return client.post("/api/auth/login", json={"senha": senha})


def test_sem_login_me_diz_que_nao_esta_logado(client):
    resposta = client.get("/api/auth/me")

    assert resposta.status_code == 200
    assert resposta.json() == {"logado": False}


def test_senha_certa_faz_login(client):
    resposta = entrar(client)

    assert resposta.status_code == 200
    assert resposta.json() == {"logado": True}
    assert client.get("/api/auth/me").json() == {"logado": True}


def test_senha_errada_e_recusada(client):
    resposta = entrar(client, "senha-errada")

    assert resposta.status_code == 401
    assert client.get("/api/auth/me").json() == {"logado": False}


def test_cookie_de_sessao_e_httponly_e_samesite(client):
    resposta = entrar(client)
    cookie = resposta.headers["set-cookie"].lower()

    assert cookie.startswith("sessao_painel=")
    assert "httponly" in cookie  # o JavaScript da página não consegue ler
    assert "samesite=lax" in cookie


def test_cookie_nao_contem_a_senha(client):
    resposta = entrar(client)

    assert SENHA_DE_TESTE not in resposta.headers["set-cookie"]


def test_logout_encerra_a_sessao(client):
    entrar(client)

    resposta = client.post("/api/auth/logout")

    assert resposta.status_code == 200
    assert client.get("/api/auth/me").json() == {"logado": False}


def test_cookie_alterado_e_ignorado(client):
    entrar(client)
    valor = client.cookies.get("sessao_painel")
    # Simula alguém mexendo no cookie: troca o primeiro caractere, que faz
    # parte dos dados assinados. Um navegador novo recebe só o cookie alterado.
    alterado = ("f" if valor[0] != "f" else "g") + valor[1:]
    outro = TestClient(app, cookies={"sessao_painel": alterado})
    sem_mexer = TestClient(app, cookies={"sessao_painel": valor})

    assert sem_mexer.get("/api/auth/me").json() == {"logado": True}
    assert outro.get("/api/auth/me").json() == {"logado": False}


def test_sem_hash_no_env_ninguem_entra(client, monkeypatch):
    monkeypatch.setattr(settings, "admin_password_hash", SecretStr(""))

    assert entrar(client).status_code == 401
    assert entrar(client, "").status_code == 401


def test_muitas_tentativas_erradas_bloqueiam_o_login(client):
    for _ in range(MAX_TENTATIVAS):
        assert entrar(client, "senha-errada").status_code == 401

    # Bloqueado: nem a senha certa entra agora.
    resposta = entrar(client)

    assert resposta.status_code == 429
    assert int(resposta.headers["retry-after"]) > 0
    assert client.get("/api/auth/me").json() == {"logado": False}


def test_login_certo_zera_as_tentativas_erradas(client):
    for _ in range(MAX_TENTATIVAS - 1):
        entrar(client, "senha-errada")

    assert entrar(client).status_code == 200

    # A contagem recomeçou: mais uma senha errada não bloqueia.
    assert entrar(client, "senha-errada").status_code == 401
    assert entrar(client).status_code == 200


def test_login_sem_campo_senha_e_invalido(client):
    resposta = client.post("/api/auth/login", json={})

    assert resposta.status_code == 422

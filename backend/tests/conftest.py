"""Ferramentas compartilhadas pelos testes (fixtures do pytest)."""

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.auth.limite import limite_de_login
from app.auth.senha import gerar_hash
from app.config import settings
from app.main import app

SENHA_DE_TESTE = "senha-de-teste-123"
# Calculado uma vez só, porque o Argon2 é lento de propósito.
HASH_DE_TESTE = gerar_hash(SENHA_DE_TESTE)


@pytest.fixture(autouse=True)
def senha_configurada(monkeypatch):
    """Em todo teste, finge que o .env tem o hash da SENHA_DE_TESTE.

    O monkeypatch desfaz a troca no fim de cada teste. Também zeramos o
    limite de tentativas, para um teste não atrapalhar o outro.
    """
    monkeypatch.setattr(settings, "admin_password_hash", SecretStr(HASH_DE_TESTE))
    limite_de_login.limpar_tudo()
    yield
    limite_de_login.limpar_tudo()


@pytest.fixture
def client():
    """Um "navegador" de teste novo, sem cookies, para cada teste."""
    return TestClient(app)

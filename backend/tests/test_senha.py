"""Testes do hash e da conferência da senha."""

from app.auth.senha import gerar_hash, verificar_senha


def test_hash_nao_contem_a_senha():
    hash_gerado = gerar_hash("senha-de-teste-123")

    assert "senha-de-teste-123" not in hash_gerado
    assert hash_gerado.startswith("$argon2id$")


def test_senha_certa_confere():
    hash_gerado = gerar_hash("senha-de-teste-123")

    assert verificar_senha("senha-de-teste-123", hash_gerado) is True


def test_senha_errada_nao_confere():
    hash_gerado = gerar_hash("senha-de-teste-123")

    assert verificar_senha("outra-senha", hash_gerado) is False


def test_hash_vazio_nunca_confere():
    # Acontece quando o .env ainda não tem ADMIN_PASSWORD_HASH.
    assert verificar_senha("", "") is False
    assert verificar_senha("qualquer", "") is False


def test_hash_mal_formado_nao_da_erro():
    assert verificar_senha("qualquer", "isto-nao-e-um-hash") is False


def test_mesma_senha_gera_hashes_diferentes():
    # O Argon2 mistura um "sal" aleatório em cada hash. Assim duas pessoas
    # com a mesma senha não teriam o mesmo hash.
    assert gerar_hash("igual-igual-igual") != gerar_hash("igual-igual-igual")

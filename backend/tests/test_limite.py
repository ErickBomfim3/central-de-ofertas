"""Testes do limite de tentativas, inclusive a passagem do tempo."""

from app.auth import limite
from app.auth.limite import LimiteDeTentativas


def test_bloqueia_ao_atingir_o_maximo():
    contador = LimiteDeTentativas(maximo=3, janela=60)
    for _ in range(3):
        assert contador.esta_bloqueado("1.2.3.4") is False
        contador.registrar_falha("1.2.3.4")

    assert contador.esta_bloqueado("1.2.3.4") is True


def test_cada_ip_tem_sua_contagem():
    contador = LimiteDeTentativas(maximo=1, janela=60)
    contador.registrar_falha("1.1.1.1")

    assert contador.esta_bloqueado("1.1.1.1") is True
    assert contador.esta_bloqueado("2.2.2.2") is False


def test_libera_depois_da_janela(monkeypatch):
    # Em vez de esperar de verdade, trocamos o "relógio" do módulo.
    agora = [1000.0]
    monkeypatch.setattr(limite.time, "monotonic", lambda: agora[0])

    contador = LimiteDeTentativas(maximo=2, janela=60)
    contador.registrar_falha("1.2.3.4")
    contador.registrar_falha("1.2.3.4")
    assert contador.esta_bloqueado("1.2.3.4") is True
    assert contador.segundos_ate_liberar("1.2.3.4") > 0

    agora[0] += 61  # passou 1 minuto e 1 segundo

    assert contador.esta_bloqueado("1.2.3.4") is False
    assert contador.segundos_ate_liberar("1.2.3.4") == 0

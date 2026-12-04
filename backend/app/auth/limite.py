"""Limite de tentativas erradas de login.

Se alguém errar a senha muitas vezes seguidas a partir do mesmo endereço IP,
o login fica bloqueado por um tempo para esse IP. Isso atrapalha quem tenta
adivinhar a senha testando várias combinações.

Os dados ficam só na memória do servidor: se o servidor reiniciar, a
contagem zera. Para um painel de um usuário só, isso é suficiente.
"""

import time

MAX_TENTATIVAS = 5
JANELA_EM_SEGUNDOS = 15 * 60  # 15 minutos


class LimiteDeTentativas:
    def __init__(self, maximo: int = MAX_TENTATIVAS, janela: int = JANELA_EM_SEGUNDOS) -> None:
        self.maximo = maximo
        self.janela = janela
        # Para cada IP, a lista dos horários (em segundos) das tentativas erradas.
        self._falhas: dict[str, list[float]] = {}

    def _falhas_recentes(self, ip: str) -> list[float]:
        """Devolve as falhas do IP dentro da janela, descartando as antigas."""
        agora = time.monotonic()
        recentes = [t for t in self._falhas.get(ip, []) if agora - t < self.janela]
        self._falhas[ip] = recentes
        return recentes

    def esta_bloqueado(self, ip: str) -> bool:
        return len(self._falhas_recentes(ip)) >= self.maximo

    def segundos_ate_liberar(self, ip: str) -> int:
        """Quanto falta para a falha mais antiga sair da janela."""
        recentes = self._falhas_recentes(ip)
        if len(recentes) < self.maximo:
            return 0
        return max(1, int(self.janela - (time.monotonic() - recentes[0])) + 1)

    def registrar_falha(self, ip: str) -> None:
        self._falhas_recentes(ip).append(time.monotonic())

    def limpar(self, ip: str) -> None:
        """Zera a contagem do IP (usado depois de um login certo)."""
        self._falhas.pop(ip, None)

    def limpar_tudo(self) -> None:
        self._falhas.clear()


# Uma única instância, usada pela rota de login.
limite_de_login = LimiteDeTentativas()

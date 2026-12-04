"""Hash e conferência da senha do painel.

A senha nunca é guardada como texto. Guardamos só o "hash" dela: uma espécie
de impressão digital que não dá para reverter. Para conferir uma senha
digitada, calculamos de novo e comparamos com o hash guardado.

Usamos o Argon2 (biblioteca argon2-cffi), o algoritmo recomendado hoje para
senhas. Ele é lento de propósito, o que atrapalha quem tenta adivinhar a
senha testando milhões de combinações.
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

# Os parâmetros padrão da biblioteca já seguem a recomendação atual.
_hasher = PasswordHasher()


def gerar_hash(senha: str) -> str:
    """Devolve o hash da senha, pronto para colocar no .env."""
    return _hasher.hash(senha)


def verificar_senha(senha: str, hash_guardado: str) -> bool:
    """Diz se a senha digitada corresponde ao hash guardado.

    Devolve False (em vez de dar erro) quando a senha está errada ou quando
    o hash guardado está vazio ou mal formado, por exemplo se o .env ainda
    não foi preenchido. Assim ninguém entra por engano.
    """
    if not hash_guardado:
        return False
    try:
        return _hasher.verify(hash_guardado, senha)
    except (VerificationError, InvalidHashError):
        return False

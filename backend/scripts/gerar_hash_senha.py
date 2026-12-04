"""Gera o hash da senha do painel para colocar no .env.

Como usar (dentro da pasta backend/, com o ambiente virtual ativo):

    python -m scripts.gerar_hash_senha

O script pede a senha duas vezes (sem mostrar na tela) e imprime a linha
pronta para copiar no .env. A senha em si não é salva em lugar nenhum.
"""

from getpass import getpass

from app.auth.senha import gerar_hash

TAMANHO_MINIMO = 12


def main() -> None:
    senha = getpass("Digite a nova senha do painel: ")
    if len(senha) < TAMANHO_MINIMO:
        print(f"A senha precisa ter pelo menos {TAMANHO_MINIMO} caracteres.")
        return

    if getpass("Digite a senha de novo: ") != senha:
        print("As senhas não conferem. Nada foi gerado.")
        return

    # Aspas simples: o hash tem vários "$", e assim o .env não tenta
    # interpretá-los como variáveis.
    print("\nCopie a linha abaixo para o seu .env:\n")
    print(f"ADMIN_PASSWORD_HASH='{gerar_hash(senha)}'")


if __name__ == "__main__":
    main()

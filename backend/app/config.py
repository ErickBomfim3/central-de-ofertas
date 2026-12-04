"""Configurações da aplicação.

Os valores vêm de variáveis de ambiente ou do arquivo .env na raiz do
projeto. Assim nenhuma senha ou token fica escrito no código.
"""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Pasta raiz do projeto (dois níveis acima de backend/app/).
RAIZ_DO_PROJETO = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=RAIZ_DO_PROJETO / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Geral
    app_name: str = "Central de Ofertas"

    # Banco de dados. Por padrão, um arquivo SQLite dentro da pasta backend/,
    # com caminho completo para ser sempre o mesmo arquivo, de qualquer pasta.
    database_url: str = f"sqlite:///{(RAIZ_DO_PROJETO / 'backend' / 'central_de_ofertas.db').as_posix()}"

    # Login do painel. ADMIN_PASSWORD_HASH guarda só o hash da senha (gerado
    # com o script scripts/gerar_hash_senha.py), nunca a senha em si.
    # SESSION_SECRET é a chave que assina o cookie de sessão do painel.
    admin_password_hash: SecretStr = SecretStr("")
    session_secret: SecretStr = SecretStr("")
    # Quanto tempo o login dura antes de pedir a senha de novo.
    session_max_age_horas: int = 12
    # True em produção (com HTTPS): o navegador só envia o cookie por HTTPS.
    # Fica False no computador local, que usa http://.
    cookie_somente_https: bool = False

    # Shopee (preenchidos quando o acesso à API for liberado)
    shopee_app_id: str = ""
    shopee_secret: SecretStr = SecretStr("")
    shopee_api_url: str = ""

    # Telegram (preenchidos na fase do Telegram)
    telegram_bot_token: SecretStr = SecretStr("")
    telegram_channel_id: str = ""


settings = Settings()

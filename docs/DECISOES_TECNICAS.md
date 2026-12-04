# Decisões técnicas

Registro das decisões importantes do projeto: o que foi decidido, quando e por quê. Serve para lembrar, no futuro, o motivo de cada escolha.

---

## 2026-12-03: Revisão da ordem do roadmap (requisitos v1.1)

**Decisão:** o roadmap passou a ser:

1. Fundação
2. Interface do painel **e login**
3. Banco e regras de negócio
4. **Telegram** (publicação real de produto cadastrado ou colado manualmente, mensagem por template fixo, sem IA)
5. **Integração Shopee**
6. Processamento (filtros, duplicatas, qualidade e, só no fim, IA como melhoria opcional das mensagens)
7. Automação
8. Testes e implantação

**Antes:** 1 Fundação · 2 Interface · 3 Banco e regras · 4 Shopee · 5 Processamento/IA · 6 Telegram · 7 Automação · 8 Testes e implantação.

**Por quê:**

- **Login ganhou uma fase.** O documento exige painel privado com autenticação, mas nenhuma fase previa construí-la. Fazer junto com a interface evita deixar o painel aberto "para depois".
- **Telegram antes da Shopee.** A integração com a Shopee depende de aprovação do programa de afiliados, que não controlamos e pode demorar. O Telegram depende só de criar um bot. Com ele pronto, o sistema já tem valor real: cadastrar uma oferta à mão, aprovar no painel e publicar no canal.
- **Pedir o acesso à API da Shopee já na Fase 1.** É o maior risco do projeto. Pedindo cedo, a espera acontece em paralelo com as outras fases.
- **IA por último e opcional.** O requisito 6.4 diz que o sistema não pode depender de IA. Um template fixo resolve as mensagens primeiro; a IA entra depois como melhoria.

**Impacto:** nenhuma regra de negócio mudou. Só a ordem das fases (seção 14 do `REQUISITOS_DO_SISTEMA.md`, agora versão 1.1) e o roadmap do `README.md`.

---

## 2026-12-03: Decisões da Fase 1 (Fundação)

**Versões fixas nas dependências.** O `requirements.txt` usa `==` e o frontend tem `package-lock.json`.
Assim o projeto instala as mesmas versões em qualquer computador e não quebra sozinho quando sai uma versão nova.

**Configurações com pydantic-settings e `SecretStr`.** Os valores vêm do `.env` (fora do Git). Tokens e
senhas usam `SecretStr`, que aparece como `**********` se for impresso, para não vazar em logs.

**Banco SQLite com caminho completo.** O padrão `./central_de_ofertas.db` criaria arquivos diferentes
dependendo da pasta de onde o servidor é rodado. O padrão agora é sempre `backend/central_de_ofertas.db`.

**`httpx2` nos testes.** O Starlette (base do FastAPI) declara `httpx` obsoleto para o `TestClient` e pede
`httpx2`. Conferimos que o pacote é oficial: mantido pela Pydantic, código em `github.com/pydantic/httpx2`.

**Frontend gerado com Vite e Tailwind 4 pelo plugin do Vite.** É o caminho recomendado hoje pelas duas
ferramentas e exige pouca configuração (uma linha no CSS e um plugin).

**Micro-etapas com um PR cada.** A Fase 1 foi dividida em 7 etapas pequenas para dar tempo de entender
cada mudança. As etapas 1.4 a 1.6 foram juntas num PR a pedido do Erick, com um commit por etapa.

---

## 2026-12-04: Decisões da Fase 2 (Interface e login)

**Ordem das etapas.** As telas esperam os desenhos do Erick. Por isso, primeiro entram as partes que não
dependem do visual: as rotas do frontend e o login no backend.

**React Router (`react-router` 8.5.3) no modo "declarativo".** É a biblioteca de rotas mais usada com React,
mantida pela equipe do Remix (`github.com/remix-run/react-router`). Usamos o modo mais simples
(`<BrowserRouter>`, `<Routes>` e `<Route>`): uma lista de "endereço → página", sem carregamento de dados
pelo roteador, que não precisamos agora. Versão fixa com `--save-exact`.

**Login de um usuário só, sem tabela de usuários.** O painel tem um único dono. Basta guardar no `.env` o
hash da senha (`ADMIN_PASSWORD_HASH`). Se um dia houver vários usuários (SaaS), aí sim entra uma tabela.

**Argon2 para o hash da senha (`argon2-cffi` 25.1.0).** É o algoritmo recomendado hoje pela OWASP para
senhas: lento de propósito e com "sal" aleatório, o que dificulta adivinhar a senha por tentativa e erro.
Pacote oficial, mantido por Hynek Schlawack (`github.com/hynek/argon2-cffi`). Usamos os parâmetros padrão da
biblioteca. A senha mínima tem 12 caracteres.

**Hash vazio ou inválido nunca libera o acesso.** Se o `.env` não tiver `ADMIN_PASSWORD_HASH`, ninguém entra.
Preferimos o painel trancado por engano a aberto por engano.

**Sessão em cookie assinado (`SessionMiddleware` do Starlette + `itsdangerous` 2.2.0), não JWT no navegador.**
Depois do login, o backend manda um cookie `sessao_painel` assinado com o `SESSION_SECRET`. O cookie é
`HttpOnly` (o JavaScript da página não consegue ler, então um script malicioso não o rouba) e `SameSite=Lax`
(o navegador não o envia em pedidos que outros sites disparam). Guardar um token no `localStorage` deixaria
o token ao alcance de qualquer script da página. O `itsdangerous` é oficial, do projeto Pallets (o mesmo do
Flask), código em `github.com/pallets/itsdangerous`, e é o que o próprio Starlette usa para assinar.
O cookie é assinado, não criptografado: dá para ler o conteúdo (`{"logado": true}`), mas não para alterá-lo.
Por isso nunca guardamos nada secreto na sessão.

**Limitações aceitas da sessão em cookie.** Sair apaga o cookie do navegador, mas uma cópia roubada antes
continuaria valendo até expirar (12 horas por padrão, `SESSION_MAX_AGE_HORAS`). Trocar o `SESSION_SECRET`
derruba todas as sessões de uma vez. Para um painel de um usuário, é um bom equilíbrio entre segurança e
simplicidade.

**Sem `SESSION_SECRET`, chave aleatória temporária.** O servidor sobe mesmo assim, avisa no log e gera uma
chave a cada início (quem estiver logado sai quando o servidor reinicia). Nunca usamos chave vazia ou fixa
no código.

**Limite de 5 senhas erradas a cada 15 minutos, por IP.** Depois disso, o login responde 429 ("muitas
tentativas") até a janela passar, mesmo com a senha certa. A contagem fica na memória do servidor e zera
ao reiniciar. Contar por IP evita que um estranho bloqueie o seu acesso errando a senha de outro lugar.

**`cookie_somente_https` desligado por padrão.** No computador local o painel usa `http://`. Em produção,
com HTTPS (Fase 8), ligamos `COOKIE_SOMENTE_HTTPS=true` para o cookie nunca trafegar sem criptografia.

**Proteção das rotas com a dependência `exigir_login`.** Toda rota administrativa recebe
`Depends(exigir_login)`, que responde 401 ("Faça login para continuar.") sem sessão válida. Um teste
"rede de segurança" pega todas as rotas `/api` da documentação automática (OpenAPI), chama cada uma sem
login e falha se alguma não responder 401. Assim, esquecer a proteção numa rota nova quebra os testes
em vez de deixar o painel aberto. Só `/api/auth/login`, `/logout`, `/me` e `/health` ficam públicas.

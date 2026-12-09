# Loja do Gabriel

Loja comunitária pessoal para reunir apps no umbrelOS.

## Apps disponíveis

- **Ownbrief** (`gabriel-ownbrief`) — agregador de feeds RSS e Atom para
  umbrelOS 2.0.1 em Intel x86_64.
- **Securo** (`gabriel-securo`) — finanças pessoais com suporte a MCP no
  umbrelOS em x86_64. [Configurar o Securo no Hermes](#securo-e-hermes)
- **Mitra** (`gabriel-mitra`) — calendário e tarefas para umbrelOS 2.0.1 em
  Intel x86_64. [Configurar o Mitra](#mitra)
- **Hermes WebUI** (`gabriel-hermes-webui`) — interface web com uma instância
  própria do Hermes Agent para umbrelOS 2.0.1 em x86_64.
  [Configurar o Hermes WebUI](#hermes-webui)

Para adicionar a loja, abra a **App Store** do Umbrel, entre em **Community
App Stores** e cole a URL GitHub deste repositório. Instale o app desejado e
abra-o pelo painel do Umbrel.
[Importação de lojas comunitárias](https://github.com/getumbrel/umbrel-community-app-store#how-to-use)

## Adicionar apps à loja

1. Preserve `id: gabriel` no arquivo `umbrel-app-store.yml`. Use o prefixo
   `gabriel-` nos IDs dos apps desta loja.
2. Escolha um ID único com esse prefixo, como `gabriel-meu-app`. Crie uma
   pasta na raiz com esse mesmo nome e inclua nela `umbrel-app.yml` e
   `docker-compose.yml`. Use o ID completo no campo `id` do manifesto.
   [Template oficial](https://github.com/getumbrel/umbrel-community-app-store/tree/1b147ae7209f42ef37917a94af2d99cf5b77cc7d)
3. Defina uma porta livre no manifesto e configure o `APP_HOST` do proxy
   com o nome do contêiner no formato `<id-do-app>_<serviço>_1`. Use imagens
   compatíveis com a arquitetura de destino. Para dados persistentes, use
   caminhos sob `${APP_DATA_DIR}/data`.
4. Valide a instalação e a atualização no Umbrel. Em versões posteriores,
   aumente a versão no manifesto e preserve o ID, o diretório e os caminhos
   de dados do app.

## Mitra

Abra o Mitra pelo painel do Umbrel. A porta `3083` é do gateway autenticado,
que encaminha as requisições à porta `3000` do contêiner. Mantenha a
autenticação do gateway ligada. O Mitra inicia com um único perfil local e
usa o login do Umbrel para proteger o acesso.

Por padrão, `MITRA_URL` usa `http://<nome-do-umbrel>.local:3083`. Se você
acessar por HTTPS ou por outro endereço fixo, ajuste `MITRA_URL` nas
configurações do app para a origem exata do navegador, com protocolo e porta
quando necessário. O Mitra usa essa URL para links absolutos e redirecionamentos
de OAuth/OIDC, e marca os cookies dessas integrações como `Secure` quando
ela usa HTTPS. Instalação como PWA e lembretes no navegador requerem HTTPS
em acesso pela rede. [Configuração do Mitra v0.8.0](https://github.com/a11delavar/mitra/blob/v0.8.0/docs/configuration.pt.md)

Faça backup de `${APP_DATA_DIR}/data/mitra` com o app parado. A pasta guarda
o SQLite, os anexos e as configurações. [Backup e restauração](https://github.com/a11delavar/mitra/blob/v0.8.0/docs/backups.pt.md)

## Hermes WebUI

1. Abra o Hermes WebUI pelo painel do Umbrel e entre com sua conta Umbrel.
   Mantenha a autenticação do gateway ligada nas configurações do app. O
   login protege a interface, a API e o terminal integrado. A porta `3084`
   pertence ao gateway, que encaminha as requisições para a porta `8787`
   em uma rede Docker exclusiva do app.
2. Aguarde a primeira inicialização. O contêiner baixa e verifica o código
   do Hermes Agent v0.23.6 e instala as dependências do WebUI e do agente.
   Essa etapa precisa de internet e pode levar alguns minutos. Se o gateway
   ainda indicar que o app está iniciando, consulte os logs do app no Umbrel.
3. No assistente inicial, escolha um provedor e um modelo. Informe a chave
   de API ou autorize a conta do provedor quando solicitado. Para um servidor
   de modelos próprio, use uma URL acessível a partir do contêiner.
   `localhost` aponta para o próprio contêiner. Envie uma mensagem de teste
   para confirmar a configuração. [Assistente de configuração do Hermes WebUI](https://github.com/nesquena/hermes-webui/blob/v0.52.777/docs/onboarding.md)

Esta instalação tem seu próprio agente, perfis, credenciais, conversas e
arquivos de trabalho. Ela começa com dados vazios e funciona de forma
independente do app oficial Hermes Agent e de outras instalações. Faça backup
de `${APP_DATA_DIR}/data/hermes` com o app parado. Atualize a imagem e o agente
pelo pacote da loja, preservando essa pasta. O agente roda dentro do WebUI
para o chat. Tarefas agendadas e integrações de mensagens que precisam do
daemon Hermes Gateway exigem configuração separada. [Modos Docker do Hermes WebUI](https://github.com/nesquena/hermes-webui/blob/v0.52.777/docs/docker.md)

Com o PyYAML disponível, rode `python3 -m unittest discover -s scripts -p test_hermes_webui.py -v`
para conferir o manifesto, o gateway e o volume do pacote.

## Ownbrief

O Ownbrief usa a porta `3081` do gateway autenticado do Umbrel e uma rede
privada para o nginx e a API. A interface acessa `/api/v1` e `/health` na
mesma origem. O Compose usa imagens públicas, sem builds no Umbrel.
[Gateway do umbrelOS 2.0.1](https://github.com/getumbrel/umbrel/blob/2.0.1/packages/umbreld/source/modules/app-gateway/app-gateway.ts)

### Preparar uma atualização

1. Gere a versão no workflow de publicação do repositório público do Ownbrief.
   Garanta que os dois pacotes GHCR estejam públicos e salve o JSON do resumo
   em um arquivo local.
2. A partir desta pasta, rode:

   ```bash
   python3 scripts/prepare_release.py /caminho/ownbrief-release.json
   git status --short
   ```

   O script acessa o GHCR sem credencial, confere os digests, a arquitetura
   `linux/amd64` e as labels de origem, versão e revisão de ambas as imagens.
   Só depois atualiza o Compose e o manifesto do Ownbrief. Use uma versão
   maior que a registrada no manifesto, revise os dois arquivos juntos e atualize
   `releaseNotes`.

Rode os testes locais do preparador com `python3 -m unittest discover -s scripts -v`.
Eles usam respostas de registro simuladas.

### Verificar no Umbrel

- Abra o app pelo painel e confira os contadores. Em seguida, abra o mesmo
  endereço em uma janela privada sem sessão. Confirme que tanto a página quanto
  `/api/v1/stats` exigem autenticação. Mantenha a autenticação do gateway ligada
  nas configurações avançadas do app.
- Nas ferramentas de rede do navegador, confirme que `/health` retorna
  `"database":"ok"` e que `/api/v1/stats` usa a origem da interface.
- Crie uma pasta de teste. Reinicie o Ownbrief pelo Umbrel, confira a pasta e
  apague-a. Confira os logs da API, que devem mostrar o Alembic e o Uvicorn
  iniciando. API e banco ficam em redes privadas e o nginx é acessado pelo
  gateway, de modo que o Compose não publica portas.

### Dados e compatibilidade

Preserve o ID `gabriel-ownbrief`, o diretório de mesmo nome e o volume
persistente do PostgreSQL 16 em `${APP_DATA_DIR}/data/postgres` nas próximas
atualizações. O Umbrel gerencia essa raiz de dados e deriva `APP_SEED` para o
ID do app. O Compose usa esse valor como senha do banco.

O Umbrel trata `gabriel-ownbrief` como uma nova instalação, com
`APP_DATA_DIR` e `APP_SEED` próprios. Para recuperar dados da instalação
anterior (`ownbrief-ownbrief`) ou transferi-los para outro Umbrel, restaure
um backup lógico no banco da instalação de destino, com a credencial dela.
Faça backup antes de atualizar ou desinstalar.

Se já usava o Ownbrief pelo Dockge, a instalação nativa começa com seu próprio
banco. Para transferir os dados, faça um `pg_dump` na origem e restaure em uma
instalação nativa separada. O volume do Dockge permanece com a stack antiga.

## Securo e Hermes

O pacote `0.25.0+umbrel.1` mantém as imagens Securo 0.25.0 para
`linux/amd64`. O serviço `mcp-server` reutiliza a imagem do backend e aguarda
o banco, o Redis e a migração. O backend usa `http://mcp-server:8765/mcp`
pela rede Docker do Securo. A interface web continua na porta `3082`, com
autenticação do Umbrel. O MCP fica fora desse gateway e o único bind no
host é `127.0.0.1:8765`. A proteção do bind em loopback requer Docker Engine
28.0.0 ou posterior.
[Compose do Securo 0.25.0](https://github.com/securo-finance/securo/blob/v0.25.0/docker-compose.prod.yml#L303-L317),
[Publicação de portas no Docker](https://docs.docker.com/engine/network/port-publishing/).

A atualização usa o mesmo ID `gabriel-securo`, os mesmos caminhos em
`${APP_DATA_DIR}/data` e o mesmo `APP_SEED`. Atualize a instalação existente
pelo Umbrel para preservar o banco, os anexos, os backups e a base de
conhecimento. O backend e o MCP derivam a chave de assinatura dos JWTs a
partir da `SECRET_KEY` que a instalação já usa.
[Derivação da chave MCP no Securo 0.25.0](https://github.com/securo-finance/securo/blob/v0.25.0/backend/app/agents/mcp/keys.py).

### Conectar o Hermes

1. No Securo, selecione o espaço de trabalho que o Hermes poderá acessar.
   Com uma conta que tenha permissão de escrita nele, abra **Agentes →
   Conexões → Acesso MCP externo** e clique em **Gerar token**. O JWT é
   vinculado ao usuário e ao espaço de trabalho e expira em 90 dias por padrão.
   Use esse JWT como credencial Bearer.
   [Emissão do token no Securo 0.25.0](https://github.com/securo-finance/securo/blob/v0.25.0/backend/app/agents/api/mcp_tokens.py).
2. Se o Hermes rodar diretamente no host Umbrel, use o loopback do host.
   Se ele rodar em outra máquina, mantenha este túnel aberto na máquina que
   executa o Hermes, usando o endereço e a conta SSH do seu Umbrel:

   ```bash
   ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 usuario@umbrel.local
   ```

   Em um contêiner, o loopback pertence ao próprio contêiner. Execute o
   túnel no mesmo namespace de rede do processo Hermes para usar esse endereço.
3. No `.env` do perfil Hermes ativo (por padrão, `~/.hermes/.env`), salve o
   token em `MCP_SECURO_API_KEY`, com permissões de leitura restritas ao
   usuário do Hermes. Adicione a entrada abaixo a `mcp_servers` no
   `config.yaml` do mesmo perfil. O exemplo habilita duas ferramentas de
   consulta. O transporte é Streamable HTTP.

   ```yaml
   mcp_servers:
     securo:
       url: "http://127.0.0.1:8765/mcp"
       headers:
         Authorization: "Bearer ${MCP_SECURO_API_KEY}"
       tools:
         include: [list_transactions, get_net_worth]
   ```

   [MCP no Hermes Agent](https://hermesagent.com/docs/user-guide/features/mcp),
   [Especificação Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http).
4. Execute `hermes mcp test securo` para verificar se o Hermes consegue
   autenticar e listar ferramentas. Inicie uma nova sessão ou execute
   `/reload mcp` em uma sessão aberta para carregar a configuração.

O Securo revalida o acesso ao espaço e as permissões a cada chamada de
ferramenta. No Securo 0.25.0, ferramentas que aceitam `apply: true` podem
gravar diretamente quando o token externo representa um usuário com
permissão de escrita. O filtro `include` do exemplo limita o conjunto
exposto ao Hermes a consultas. Qualquer cliente com o mesmo JWT pode chamar
as ferramentas que o Securo autoriza para aquele usuário.
[Autorização do MCP no Securo 0.25.0](https://github.com/securo-finance/securo/blob/v0.25.0/backend/mcp_server/registry.py#L112-L137).

Para substituir um token expirado, gere outro no painel, atualize o `.env`
do Hermes e recarregue a conexão. Para invalidar todos os tokens MCP antes
do vencimento, configure uma nova `AGENTS_MCP_JWT_SECRET` aleatória e
idêntica no ambiente compartilhado do backend e do MCP no Compose, e
reinicie os serviços que usam essa configuração. Preserve a `SECRET_KEY`
e o `APP_SEED`.

### Verificar a conexão

Com o túnel ativo ou no próprio host Umbrel, `GET /health` em
`http://127.0.0.1:8765` retorna o estado do processo e a quantidade de
ferramentas. `POST /mcp` sem o Bearer deve retornar `401`. O Securo
responde a `GET /mcp` com `405`. Para verificar o escopo do token, execute
uma consulta pelo Hermes e confira se os resultados pertencem ao espaço
de trabalho selecionado.

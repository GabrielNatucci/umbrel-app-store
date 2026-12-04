# Loja do Gabriel

Loja comunitária pessoal para reunir apps no umbrelOS.

## Apps disponíveis

- **Ownbrief** (`gabriel-ownbrief`) — agregador de feeds RSS e Atom para
  umbrelOS 2.0.1 em Intel x86_64.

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

# Loja comunitária do Ownbrief

Loja nativa para **umbrelOS 2.0.1 em Intel x86_64**. O app usa o prefixo
`ownbrief-`, a porta `3081` do gateway autenticado do Umbrel e a rede privada
do app para o nginx e a API. A interface acessa `/api/v1` e `/health` na mesma
origem. O Compose usa imagens públicas, sem builds no Umbrel.
[Template oficial](https://github.com/getumbrel/umbrel-community-app-store/tree/1b147ae7209f42ef37917a94af2d99cf5b77cc7d)
· [Gateway do umbrelOS 2.0.1](https://github.com/getumbrel/umbrel/blob/2.0.1/packages/umbreld/source/modules/app-gateway/app-gateway.ts)

## Preparar a primeira versão

1. Gere a versão no workflow de publicação do repositório público do Ownbrief.
   Torne os dois pacotes GHCR públicos e salve o JSON do resumo em um arquivo em
   sua máquina. A loja começa desativada até que as duas imagens estejam disponíveis.
2. A partir desta pasta, rode:

   ```bash
   python3 scripts/prepare_release.py /caminho/ownbrief-release.json
   git status --short
   ```

   O script acessa o GHCR sem credencial, confere os digests, a arquitetura
   `linux/amd64` e as labels de origem, versão e revisão de ambas as imagens.
   Só depois atualiza o Compose e habilita a listagem. Revise os dois arquivos
   juntos antes de publicar a loja em um repositório GitHub público próprio.
   Em atualizações, use uma versão maior e revise também `releaseNotes`.
3. Com a loja pública, abra a **App Store** do Umbrel, entre em **Community App
   Stores**, cole a URL GitHub da loja e instale **Ownbrief**. Abra pelo painel
   do Umbrel. O acesso usa a sessão Umbrel e a porta do manifesto deve estar livre.
   [Importação de lojas comunitárias](https://github.com/getumbrel/umbrel-community-app-store#how-to-use)

Rode os testes locais do preparador com `python3 -m unittest discover -s scripts -v`.
Eles usam respostas de registro simuladas.

## Verificar no Umbrel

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

## Dados e atualizações

O PostgreSQL 16 fica no diretório persistente do app, declarado em
`${APP_DATA_DIR}/data/postgres`. O Umbrel gerencia e pode realocar essa raiz. Ele
deriva `APP_SEED` para este ID
de app e o Compose usa esse valor como senha do banco. Preserve o ID da loja,
o ID do app e o armazenamento ao atualizar. Ao transferir dados para outro
Umbrel, prefira backup lógico e restauração para usar a credencial da instalação
de destino. Faça backup antes de atualizar ou desinstalar.

Se já usava o Ownbrief pelo Dockge, a instalação nativa começa com seu próprio
banco. Para transferir os dados, faça um `pg_dump` na origem e restaure em uma
instalação nativa separada. O volume do Dockge permanece com a stack antiga.

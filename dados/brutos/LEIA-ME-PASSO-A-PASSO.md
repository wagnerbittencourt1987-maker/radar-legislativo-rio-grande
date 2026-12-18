# Passo a passo: guardar as proposições (copiar e colar)

**Ideia:** você é o carteiro. Abre a lista no portal da Câmara como um visitante comum, copia o texto e guarda em arquivos aqui. Depois o Claude arruma tudo numa tabela.

## As gavetas desta pasta
- `proposicoes/`  → as listas de proposições (começamos por aqui)
- `votacoes/`     → relatórios de votação (só depois de conferir se mostram o voto de cada vereador)
- `presencas/`    → listas de presença das sessões (depois)

## Passo a passo (proposições)

1. Abra o Chrome e entre em:
   https://cmriogrande.cittatec.com.br/portal-publico/app/documentos/proposicoes?ANO=2026
2. A página mostra poucas proposições por vez. **Desça a página devagar** até o fim. Se aparecer um botão como "carregar mais" ou "próxima página", clique nele. (Eu ainda não vi como a página carrega mais itens. Se for diferente do que descrevo, me conte o que aparece.)
3. Quando chegar ao fim do trecho, aperte **Ctrl+A** (seleciona tudo) e depois **Ctrl+C** (copia).
4. Abra o Bloco de Notas, aperte **Ctrl+V** (cola) e salve nesta pasta:
   `D:\Projetos\radar-legislativo-rio-grande\dados\brutos\proposicoes\`
   com o nome no formato: `proposicoes-2026-01-parte-01.txt`
   (ano, mês, número da parte). Exemplo: `proposicoes-2026-11-parte-02.txt`.
5. **Faça por mês.** Use o filtro de data/ano da página para pegar um mês de cada vez. Arquivos menores são mais fáceis de conferir.
6. Anote no fim do arquivo, em uma linha: `COPIADO EM: dia/mês/ano, hora` — assim sabemos de quando é o dado.
7. Quando terminar uma leva, me avise: "terminei o mês tal". Eu leio os arquivos, monto a tabela e conto quantas proposições cada vereador apresentou.

## Regras de boa conduta (para a Câmara não estranhar)
- Faça **devagar**, como uma pessoa normal. Nada de abrir dezenas de abas ao mesmo tempo.
- Copie só o que é público (a lista de proposições). Não entre em "Minha Área Privada" nem faça login.
- Não altere nada no portal.

## Por onde começar
Comece pelo **mês mais recente (dezembro/2026)** e vá voltando. Se der trabalho, não precisa pegar o ano todo: com 2 ou 3 meses já testamos o site com dados reais.

## Depois (quando você tiver fôlego)
- **Votos:** abra uma sessão (Sessões → clique no nome da sessão) e, num item votado, clique em **"Relatório de votação"**. Veja se aparece o voto de **cada vereador**. Me conte o que viu, ou cole o texto em `votacoes/`.
- **Presenças:** na lista de sessões, clique em **"Presenças"** de uma sessão e me diga se abre uma tela ou um PDF. Se for PDF, salve em `presencas/`.

## Importante
- Esses arquivos são cópia de dado público, mas **não publique** eles em lugar nenhum antes de passarmos pela conferência (validação).
- Se o pedido oficial à Câmara for atendido, os dados que eles mandarem substituem estes.

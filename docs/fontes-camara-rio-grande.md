# Fontes de dados da Câmara Municipal de Rio Grande (RS)

Pesquisa feita em 17/12/2026, só leitura, sem programar nada.

## Decisão provisória: VIÁVEL SÓ EM PARTE (falta confirmar 2 pontos)

## Onde estão os dados
- Site oficial: https://www.riogrande.rs.leg.br (feito pela empresa Città).
- Portal legislativo (sistema "EPROCLEG", da Città): https://cmriogrande.cittatec.com.br/portal-publico/
  - Proposições: /app/documentos/proposicoes
  - Sessões plenárias: /app/legislativo/sessoes/plenarias
  - Vereadores (legislatura 2025-2028): /app/legislativo/vereadores?legislatura=2025;2028
- Outros portais: transparência (camarariogrande.atende.net), SIC/e-SIC, TV Câmara no YouTube.

## Resposta às 6 perguntas
1. **API / dados abertos?** Não há API aberta documentada nem token para pedir. O portal usa uma interface interna (`/api/portal-publico/public/...`) que exige um "ID-Tenant" no cabeçalho do pedido. Não é uma API feita para o público. Não foi usada.
2. **Votação nominal (voto de cada vereador)?** Cada item da Ordem do Dia mostra o resultado (APROVADO/REJEITADO) e um botão "Relatório de votação". A sessão tem também "Votação Consolidada". **Falta abrir um relatório para confirmar se mostra o voto de cada vereador.**
3. **Presença por sessão?** Existe o botão "Presenças" em cada sessão, mais "Comparação e Quórum". **Falta confirmar o formato (tela ou PDF).**
4. **Proposições por autor?** Sim. A lista mostra tipo, número, descrição, autor(es), protocolo e data/hora, e situação (Em Andamento / Concluído).
5. **Atas?** Há botão "Ata" por sessão. Formato (PDF com texto ou imagem) ainda não conferido.
6. **Termos de uso / anti-robô?** Não encontrei termos de uso do portal. Não vi reCAPTCHA nas páginas de leitura. A página é montada pelo navegador (não vem texto pronto), então um programa simples não lê; precisaria de navegador automatizado ou de pedido formal.

## Caminhos possíveis (a decidir com o Wagner)
- **A. Pedido formal por e-mail/e-SIC** à Câmara (portalsic@camarariogrande.rs.gov.br, fone 53 3233-8500) pedindo os dados em planilha ou acesso oficial. É o caminho mais limpo e dá respaldo.
- **B. Ler o portal com navegador automatizado**, respeitando limites (poucos pedidos, horário calmo). Funciona, mas é mais frágil e vale avisar a Câmara.
- **C. Começar só com proposições** (já legíveis) e deixar votos e presença para depois.

## Vereadores (21, legislatura 2025-2028, lista do site em 17/12/2026)
Rogério Gomes (Cidadania, presidente), Repolhinho (PSDB), Fabinho (PSD), Regininha (PT), Juquinha (PSB), Eninho (MDB), Filipe de Oliveira Branco (MDB), Flavio Maciel (PL), Giovani Moralles (PRD), Glauber (PT), Júlio César Lamim (União), Lary (Podemos), Laurinha (MDB), Luka (PSDB), Nilton Machado (Republicanos), Professora Denise Rodrigues Marques (PT), Rovam Castro (PT), Salomão Moraes (Podemos), Gaúcho dos Bairros (Progressistas), Nando Ribeiro (PT), Luiz Francisco Spotorno (PT).
Atenção: o site lista 21 nomes, mas confirmar suplentes/licenças antes de publicar.

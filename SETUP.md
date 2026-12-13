# Jardim de Sofia Ferreira

## Como visualizar

Extraia o ZIP inteiro e abra [a prévia](preview/index.html) no navegador. Mantenha a pasta `assets` ao lado de `preview`. Os botões alternam idioma e tema, o brilho indica a seleção e o calendário permite consultar outros anos e selecionar flores. As capturas [diurna](preview/light.png) e [noturna](preview/dark.png) registram o visual da entrega e permanecem estáticas.

O GitHub escolhe as imagens pelo tema do visitante com `picture` e usa a versão clara como alternativa. O fundo e a tipografia do parágrafo seguem o GitHub. As imagens da assinatura usam curvas de Pinyon Script. Os links de idioma alternam entre os arquivos. O gráfico e a playlist ficam lado a lado quando há espaço e podem se empilhar. Cada faixa abre seu repositório. As notas musicais são decorativas. Os anos anteriores ficam recolhidos e o calendário tem uma variante para telas estreitas com duas faixas de semanas. A prévia HTML tem controles próprios e o README não executa JavaScript.

## Instalação após autorização

1. Faça uma cópia da versão existente de `sofiahfer/sofiahfer`. Para aparecer no perfil, o repositório deve ser público e o arquivo principal deve estar na raiz da branch padrão.
2. Em uma cópia local, extraia o conteúdo do ZIP na raiz, incluindo a pasta oculta `.github`. Evite uma pasta intermediária. Confira diferenças e remova ou desative fluxos antigos que reescrevam os mesmos arquivos.
3. Revise `README.md`, `README.en.md` e `projects.json`. Quando decidir publicar, envie as alterações para a branch padrão. Nunca inclua credenciais nos arquivos.
4. Em **Actions**, abra **Atualizar jardim** e use **Run workflow** na branch padrão. Confira o registro e os dois idiomas no perfil. O agendamento diário é às 06h27 UTC, 03h27 em Brasília, sujeito à fila do GitHub. O fluxo solicita apenas escrita em conteúdos. Regras de proteção da branch ou políticas da organização podem impedir o envio automático. Nesse caso, aplique a atualização local por uma solicitação de alteração.

## Atualização local

Use Python 3.11 ou superior com dados de fuso horário de São Paulo. No Ubuntu, a biblioteca padrão e os dados de fuso do sistema bastam. Na raiz do projeto execute

```sh
python3 -m unittest discover -s scripts -v
python3 scripts/update.py
```

Os testes funcionam sem internet. A atualização consulta o GitHub. Se necessário, forneça `GITHUB_TOKEN` pelo ambiente do processo para ampliar o limite da API. O fluxo usa o token temporário do GitHub. A página de contribuições é consultada sem autenticação.

- **Projetos.** Use três nomes distintos em `projects.json`, com a grafia exata. O primeiro recebe a capa e a linguagem com mais bytes. Os dois seguintes são links próprios. A lista aceita apenas projetos públicos elegíveis de sofiahfer. Se um projeto mudar de nome ou ficar indisponível, corrija a lista e execute de novo.
- **Textos e ilustrações.** Edite cada idioma fora dos pares de comentários `projects` e `calendar`. Preserve os marcadores. As apresentações e ilustrações incorporadas na prévia HTML são independentes e precisam da mesma edição manual. Os ícones de ferramentas são uma seleção pessoal. As capas vêm de `assets/cover-*.png` e as cores e flores dinâmicas vêm de `scripts/palette-*.json`.
- **Arquivos gerados.** O script mantém os trechos delimitados, os SVGs de faixas, roscas e calendários e os dados de `preview/data.js`. A data registra a coleta. Apenas arquivos com conteúdo diferente são substituídos. Em falha de rede, resposta inválida ou calendário incompleto, a geração para antes de gravar. Confira o erro na execução, aguarde a renovação do limite se necessário e tente novamente. Se o GitHub mudar o HTML do calendário, ajuste a função `history` antes de executar de novo.

## Origem e conferência dos dados

A consulta [de repositórios públicos](https://api.github.com/users/sofiahfer/repos?per_page=100&page=1&type=owner) percorre páginas de até 100 entradas. Exclui forks, o próprio perfil, repositórios privados e outros proprietários. Confere a URL e consulta `GET /repos/sofiahfer/{repo}/languages` para cada projeto elegível. Uma resposta vazia soma zero bytes, sem atribuir linguagem. Se todos vierem vazios, preserva a última versão. A rosca representa volume de código identificado pelo GitHub, sem filtrar por autor de commit. Acima de cinco linguagens, agrupa as demais após as quatro principais. A distribuição dos décimos restantes pelas maiores frações garante 100,0%.

O [calendário público](https://github.com/users/sofiahfer/contributions) é consultado por ano desde 2024. Cada dia usa a contagem da descrição e o nível de atividade de 0 a 4 do GitHub. O script confere a cobertura das datas e compara a soma com o total anual. Segue o que o perfil exibe publicamente, inclusive contagens anônimas se a conta decidir exibi-las. Não acessa projetos privados. Cada coluna vai de domingo a sábado. A semana inicial respeita o dia de 1º de janeiro. Datas futuras ficam vazias. O canteiro ilustrado no rodapé é independente da atividade.

## Validação em 13 de dezembro de 2026

- Dos 18 repositórios listados, 16 eram elegíveis e 6 retornaram bytes. Os outros 10 retornaram mapas vazios. A rosca ficou com HTML 78,2%, JavaScript 13,2% e CSS 8,6%.
- Os totais conferidos foram 37 contribuições em 2024, 16 em 2025 e 1 em 2026 até a coleta. Os dados por dia e por projeto estão em `preview/data.js`.
- Os três projetos responderam HTTP 200 e pertencem a sofiahfer. A linguagem predominante foi JavaScript em paginacao, HTML em PortfolioSofiaHFer2025 e CSS em Atividade-Modal. O LinkedIn devolveu HTTP 999 à consulta automatizada. O endereço fornecido foi preservado.
- No Chromium local, os dois idiomas e temas foram exercitados em 320, 375 e 960 px na prévia e em 320, 375 e 852 px na simulação de Markdown. Foram conferidos carregamento das imagens, ausência de transbordamento horizontal, alternância de idioma e tema, anos da prévia, destinos relativos e estrutura dos links. O GitHub pode aplicar espaçamentos e filtragem de HTML diferentes.
- Os testes locais cobriram paginação simulada, exclusões, arredondamento, datas incompletas, totais divergentes e falha HTTP 503 sem perda de arquivos. Reprocessar as mesmas respostas na mesma data não alterou os arquivos. Os SVGs e o YAML foram analisados localmente. O fluxo hospedado e a renderização publicada não foram executados.
- Uma execução sequencial foi interrompida pelo limite local de 80 segundos. Em uma segunda conferência, as 20 consultas reais foram feitas em paralelo, com até quatro por vez, usando a função de rede do script. Os dados e as imagens geradas foram idênticos. O fluxo entregue faz as consultas em sequência e tem limite de 15 minutos.

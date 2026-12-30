# Etapa 1, explorar: o que os portais oferecem

- **Papel:** leia sua ficha, `.claude/agents/especialista-dados-mapas.md`, e as regras em `docs/equipe/README.md`. Valem para esta tarefa inteira.
- **Leia antes:** `docs/sprints/sprint-4/PLANO.md`, `docs/equipe/instrumentos/01-roteiro-de-perguntas.md` e `reports/009-calor-chuva-e-dengue-o-que-sabemos.md`.
- **Seu arquivo:** só `docs/sprints/sprint-4/exploracao/DADOS.md`. Testes e downloads temporários ficam fora do repositório.
- **Hoje é 29/12/2026.** Oito agentes exploram ao mesmo tempo, cada um no seu tema.

## Faça

Siga o roteiro de perguntas inteiro. Abra de verdade cada fonte candidata e anote período, detalhe geográfico, última atualização, formato, licença e uma amostra do que ela diz. Traga já os primeiros números, com endereço exato. Busque também o que ninguém pediu.

Pistas para começar, não para se limitar:
- **Você é o único que acessa em lote `https://dados.fortaleza.ce.gov.br/` e `https://observai.cearadigital.ce.gov.br/`.** No primeiro, respeite 10 segundos entre acessos e não use `/api/`: páginas de conjunto e arquivos para baixar são permitidos. A lista dos 640 conjuntos já está em `data/sprint1/endpoints/samples/ckan_package_list.json`.
- No ObservAÍ, descubra pelo próprio site que indicadores existem sobre saúde, meio ambiente e clima, com período, detalhe por cidade ou bairro, fonte original e termos de uso. Só o que o site público carrega para qualquer visitante, sem login e sem contornar nada.
- Fortaleza em Mapas também vale: camadas em `data/sprint1/endpoints/samples/fortaleza_mapas_maps.json`.
- Pistas no portal: Rede de Atenção e Cuidado, relação de unidades da SDHDS, CNES, areninhas, praças, canais, limpeza de lagoas, rede de drenagem, ecopontos, alagamento nas ZEIS Pirambu e Lagamar, áreas de risco das ZEIS e intervenções em recursos hídricos.
- Traga, além do roteiro, uma tabela de até 25 conjuntos úteis para os seis capítulos: o que é, data, qualidade, licença e uso. Aponte os 3 melhores cruzamentos possíveis com a grade de `docs/data/GRADE_H3.md`.
- Pode usar o modelo local (`docs/governance/MODELOS_LOCAIS.md`) para triar títulos, conferindo o que ele escolher.

## Não faça

Coleta grande, script definitivo ou texto final: isso vem na etapa 3.

## Pronto quando

Até 1.200 palavras, com a tabela de 8 a 12 perguntas, três escolhidas, a surpresa, o que não perseguir, e uma lista curta de fontes que não abriram. Limite de tempo: cerca de 30 minutos. Entregue o que tiver, dizendo o que faltou.

## Ao terminar

No worker_done, até 250 palavras: as três perguntas com nota, a surpresa, a fonte mais valiosa, um pedido a outro tema e a avaliação do instrumento 5 em três linhas.

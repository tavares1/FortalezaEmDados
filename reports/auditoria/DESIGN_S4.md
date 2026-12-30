# Revisão de design e leitura: Sprint 4

**Modelo:** Gemini Neon (modo alto). Não construí a página; abri `site/index.html` no Chrome (360 e 1280 px) antes do código.

## Veredito: PASSA_COM_AJUSTES

## Achados
1. **5 s e S4-DADOS-04:** Tema e público claros em 360 e 1280 px; falta ação na dobra ("Ver o que fazer hoje" está três telas abaixo no celular). Bate com S4-DADOS-04 (87; 11; 2–18; 44 domingos, 7 sem aviso, 1 sem nomes), mas "valor do meio de 44 domingos" soa técnico.
2. **Celular:** Fluxo leve até a escada do protocolo, onde siglas (`ZEIS`, `ILPI`, `AGEFIS`, `VIGIDESASTRES`) cansam. Soltos/truncados: 6 `.so-leitor` cortados ("salv", "sozinho", "limpez") em `#hoje`; link órfão "As noites quentes de 2026" (cap. 1); "Emergência no calor" no cap. 5 (chuva); ícone `#vao-fora` no Ancuri.
3. **Gráficos:** Títulos verdadeiros, escalas honestas (25 em 100 = 1.444/5.663) e tabelas em todos. Em cinza, 6 funcionam; em `#g-obras`, a linha `30/12` (vs. `29/12` na fonte) some na barra azul de Santa Mônica (sem legenda). Em `#g-doencas`, falta `8,3%` na tracejada e contraste na faixa central.
4. **Técnica:** 0 JS, 0 chamada externa, 7 arquivos locais, 184 KB (61 KB gzip), 0 falha WCAG AA (mín. 5,9:1), fonte ≥16 px, teclado/foco 3 px, `<details>` abrem sem JS. Falhas: zoom texto 200% em 360 px estoura `h1` (540 px); impressão oculta "Rascunho em revisão" no topo; falta licença OFL da Archivo em "Fontes e licenças".
5. **Cartões:** Cartão 2 se sustenta. Cartão 4 diz "estações secas" (no Ceará, 2º semestre) em vez de "chuvosas secas"; cartão 5 omite "prazo longo não é atraso" e "2027"; cartão 1 omite 87% e 2%–18%; cartão 3 omite "nov/2026" e ação antecipada; prévia diz "aberto" em vez de "anunciado".

## Notas (Instrumento 3)
|Item|Mor.|Jorn.|Cien.|Trecho|
|---|:-:|:-:|:-:|---|
|Ideia central|4|4|3|"nem sempre aberto, perto ou pronto"|
|Sequência|3|4|3|Virada fev–mai liga calor à chuva|
|Necessidade|3|3|3|Enxuto; "O que não sabemos" curto|
|Alcance|3|4|4|Renda, idosos sós, rua, escolas|
|Prova|3|3|3|Fontes/tabelas; `id=824` errado|
|Honestidade|4|4|3|Ressalvas junto; print oculta aviso|
|Utilidade|3|3|3|Ações úteis; CTA longe da dobra|
|Clareza|2|3|4|Siglas e `.so-leitor` cortado|
|Respeito|4|4|4|"Morar só não prova abandono"|
|**Total**|**29**|**32**|**30**||

*Ao amigo:* "87 em 100 têm posto na semana; no domingo, 11." *Quase parei:* siglas do protocolo. *Faltou:* ação na 1ª tela.

## Ajustes por importância (troca exata)
1. **`.so-leitor` (`#hoje`):** `salv`/`sozinho`/`no`/`junta`/`pelo`/`limpez` → rótulo inteiro (ex.: `: beber água no calor`).
2. **Fonte `#g-refugios`:** `<a href="...id=824">Frente água (refugios.csv...)</a>` → texto sem jargão e link `dados/LEIA-ME.txt`.
3. **Cartão 4:** `estações secas comparadas` → `estações chuvosas secas comparadas`.
4. **Cartão 5 e prévia:** `antes de fevereiro` → `antes de fev. 2027. Prazo longo não é atraso`; prévia: `aberto` → `anunciado`.
5. **Aviso cap. 5:** `Emergência no calor: ligue 192, SAMU.` → `Em emergência, ligue 192, SAMU.`
6. **`#g-obras`:** alinhar data (`29/12/2026`), legendar barra azul (`Fim antes da chuva`) e pôr halo claro na linha de consulta.
7. **`estilo.css`:** `overflow-wrap:break-word` em `h1`; tirar `.topo-pag a` de `display:none` em `@media print`.
8. **Clareza:** `valor do meio de 44 domingos` → `metade dos 44 domingos ficou até 11; a outra, acima`; traduzir `ZEIS`, `ILPI`, `AGEFIS`, `VIGIDESASTRES`.
9. **Cap. 1 e Ancuri:** `As noites quentes de 2026` → `Levantamento anterior: noites quentes de 2026`; Ancuri: `#vao-fora` → `#vao-cidade`.
10. **OFL e `#g-doencas`:** incluir `Archivo: OFL (marca/letras/LICENCA-OFL.txt)` em `Fontes e licenças`; tracejada: `8,3% (meses iguais)`.

## O que está bom e não deve mudar
Identidade Cobogó autoral; contraste AA/AAA, 0 JS, 0 chamada externa, 61 KB gzip; abertura 87 vs. 11 portas; hachura nos refúgios; `<details>` abertos na impressão; tom calmo e digno.

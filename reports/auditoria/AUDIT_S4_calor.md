# Laudo de auditoria: Sprint 4, frente `calor`

> **Data:** 29/12/2026. **Auditor:** Claude Opus 5.6, fora da construção. **Construtor:** modelo não registrado nos arquivos.
> **Veredito geral: `REPROVADO`.** As contas de base estão certas; o problema são frases e números divergentes. Não exige nova coleta.

## Fichas

Refiz tudo com código próprio, na fonte: IBGE (`apisidra`) e ZIPs do INEP. Meu recorte de 2025 tem o mesmo SHA-256.

| Ficha | Veredito | Meu cálculo | Correção |
| :--- | :--- | :--- | :--- |
| 01 Salas | REPROVADO | 218/319; 1.444/5.663 = 25,5%; 41/319 = 12,853% | B1, R1 |
| 02 Água | REPROVADO | 491/492 = 99,8%; estadual 951/1.911 | B3 |
| 03 Ônibus | COM RESSALVA | 84.550/235.080 = 36,0%; 5,3 vezes; 5º entre 27 | B1, R2 |
| 04 Renda | COM RESSALVA | 20,2% e 6,0%; 3,4 vezes | R3 |
| 05 Quartos | REPROVADO | 478.948 = 19,75%; 5,39%; 10º | B1, R4 |
| 06 Idosos | REPROVADO | 52.396; 14,3%; 20º | B2 |

O vento confere (−1,8% no aeroporto, −1,7% no ERA5). Não verifiquei a causa dada aos 12%.

## Bloqueantes

**B1. Relatório e `fichas.json` não batem em quatro números.**

- Corrigir no JSON: escolas com todas as salas, 12,8% para **12,9%**; Salvador, 3,9% para **3,8%**. Causa: arredondamento duplo.
- Corrigir no relatório: ônibus contra carro, 5,4× para **5,3×**; moradores com mais de 2 por dormitório, 480.706 para **478.948**.

**B2. Ficha 06: "sem busca ativa no protocolo atual".** Sem fonte na ficha, soa como acusação. O [protocolo](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/publications/V01_Publica%C3%A7%C3%A3o_Protocolo.pdf) não usa "busca ativa" nem cita idoso sozinho. Mas, nas páginas 54 e 55 do PDF, manda intensificar o acompanhamento de usuários de maior risco em visitas já indicadas (NC3) e priorizá-los em ações domiciliares já previstas (NC4). Trocar o final por: **"mas são 52.396 pessoas. O protocolo municipal de calor põe idosos entre os prioritários, mas não cita os que moram sozinhos."** Citar o protocolo.

**B3. Ficha 02: "Proteção que funcionou na hora".** O Censo Escolar pergunta só se a escola "fornece água potável para o consumo humano". Não prova funcionamento em dia quente. Trocar por: **"Em 2025, 491 das 492 escolas públicas ativas de Fortaleza declararam fornecer água potável. O dado não mostra se havia água nos dias de calor."** Falta outro caso.

## Relevantes

**R1. Ficha 01 fala no presente com dado velho.** É o caso contrário mais forte. Segundo a imprensa, a prefeitura prometeu [71 escolas com todas as salas climatizadas até 1º/8/2025](https://diariodonordeste.verdesmares.com.br/ceara/com-71-escolas-com-ar-condicionado-ate-1-de-agosto-fortaleza-chegara-a-30-da-rede-climatizada-1.3672975) e relatou [35,5% das escolas climatizadas em 2026](https://diariodonordeste.verdesmares.com.br/ceara/rede-de-ensino-de-fortaleza-avanca-com-infraestrutura-e-cardapio-reformulado-1.3772549). Já os [92% são 471 escolas](https://diariodonordeste.verdesmares.com.br/ceara/fortaleza-comeca-nesta-semana-a-encerrar-aulas-mais-cedo-devido-ao-calor-a-gente-tem-que-cuidar-1.3809035), base de cerca de 512, não 319: não comparar. Redação: **"No Censo Escolar de 2025, 68,3% das escolas municipais tinham ao menos uma sala climatizada, mas só 25,5% das salas eram climatizadas. A prefeitura informa avanço depois disso."**

**R2. Ficha 03: "inclui espera e baldeação" não foi achado na [publicação do IBGE](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102210.pdf).** A página 27 fala em soma do tempo em cada meio e a pé. Trocar por: **"Soma o tempo em cada meio e a pé; estimativa da amostra do Censo."** A frase cita Recife (31,6%) e omite Salvador (37,1%): dizer **"5ª maior taxa entre as 27 capitais"**.

**R3. Ficha 04 compara coisas diferentes:** ônibus no ensino médio contra carro no superior. Trocar por: **"vão de ônibus 34,6% de quem tem ensino médio e 16,5% de quem tem superior"**. "Quem ganha" vira **"quem vive em domicílio com renda por pessoa"**. Avisar que 20,2% é o pico; até 1/4 de salário são 17,1%.

**R4. Ficha 05 esconde que Fortaleza fica abaixo do Nordeste em mais de 2 (19,8% contra 20,0%).** E "dormem" diz demais: o dado é moradores divididos por dormitórios. Redação: **"19,8% dos moradores vivem em casas com mais de 2 pessoas por dormitório, perto do Nordeste (20,0%) e acima do Brasil (18,0%); 5,4% em casas com mais de 3."**

**R5. Os testes não protegem o que será publicado.** Rodei: passa, 6/6 em 0,83 s. Plantei 4 erros em cópia externa: **0/4 pegos** (salas na frase 01; Brasil na frase 05; percentual no CSV de ônibus; idosos no CSV). Ele confere o campo `valor` e poucas células, não "todas as contas". Testar frases e CSVs.

## Menores

- Ficha 06: numerador em domicílios particulares, denominador só nos permanentes. Anotar.
- Os links das fichas abrem. Consulta anotada; licenças não confirmadas.

## Gente e história

Sem dado pessoal, número identificável, caminho local ou nome de usuário.

**Eu cortaria a 02**, que não responde a "quem não tem como fugir do calor?".

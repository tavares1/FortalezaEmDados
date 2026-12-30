# Complemento da frente `saude`: usar o SIMDA por inteiro

O dono do projeto pediu atenção especial ao SIMDA (https://simda.sms.fortaleza.ce.gov.br/simda/index). Você já usa parte dele. Encaixe estes pontos na mesma entrega, sem recomeçar:

1. **Diarreia:** abra `/simda/mdda/consolidado?agravo=A09&ano=` e `/simda/notificacao/plano?agravo=A09&ano=`. O consolidado pode ser a contagem completa e explicar 4.230 contra 26.334 casos em 2024. Se for, use-o no calendário e veja a tendência; senão, diga o que cada tela conta. A tabela por plano de tratamento e idade mostra gravidade.
2. **Leptospirose:** compare o SIMDA com o SINAN ano a ano (`tabela-investigacao`, `card-leptospirose`). Escolha uma base e explique.
3. **Calendário:** `tabela-mes-inicio-sintomas` existe para dengue, chikungunya, zika, leptospirose, leishmanioses e peçonhentos. Bom para medir tudo do mesmo jeito.
4. **Unidade/mês** e **Unidade/Classificação:** que tipo de serviço notifica primeiro? Ajuda a dizer onde a pessoa chega. Só por tipo de unidade, sem ranking de unidades.
5. **Zika em gestantes, esporotricose, leishmanioses e varicela (B01):** olhe rápido e use só se servir à história.
6. **Sala de situação** (`salasituacao.sms.fortaleza.ce.gov.br`): veja se tem tela pública sobre calor, desidratação ou atendimento nos postos.

Só leitura. Não abra nem envie `/simda/emergencia/cadastrarOportuna`, que é formulário de registro. Não use `list` ou tela que mostre caso individual. Bairro ou regional só com 10 casos ou mais, e nunca como lista de piores. Um acesso por vez, 1 segundo ou mais entre eles.

No worker_done, diga o que o SIMDA mudou nas fichas.

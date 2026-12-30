# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx>=0.27", "truststore>=0.9"]
# ///
"""Coleta fontes primárias e secundárias (imprensa para Semace 403) da frente agua.

Regras:
- Somente leitura, identificação genérica, >=1s por host, >=10s em dados.fortaleza.ce.gov.br.
- Brutos gravados em data/sprint4/agua/raw/ (fora do git).
- Manifesto gravado em data/sprint4/agua/manifesto.json (fora de raw/).
"""
from __future__ import annotations

import hashlib
import json
import ssl
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx
import truststore

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "data" / "sprint4" / "agua"
RAW_DIR = OUT_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

MODELOS = {
    "construiu": "Gemini (primeira coleta) e claude-opus-5-6 (resto da coleta, contas, fichas e report)",
    "auditou": "claude-opus-5-6, em sessão nova; ver reports/auditoria/AUDIT_S4_agua.md",
    "corrigiu": "claude-opus-5-6, em 30/12/2026, depois da auditoria",
}

TARGETS = [
    # Fortaleza em Mapas (Ipplan)
    ("fm_824_uaps", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=824", "fm_824_uaps.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    ("fm_735_cucas", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=735", "fm_735_cucas.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    ("fm_742_bibliotecas", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=742", "fm_742_bibliotecas.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    ("fm_577_terminais", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=577", "fm_577_terminais.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    ("fm_85_parque_coco", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=85", "fm_85_parque_coco.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    ("fm_86_parques_mun", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=86", "fm_86_parques_mun.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    ("fm_42_cultura_digital", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=42", "fm_42_cultura_digital.geojson", "nao confirmada (Fortaleza em Mapas / Ipplan)"),
    # Dados Abertos de Fortaleza (>=10s entre requisicoes, sem /api/)
    ("ckan_uaps_2024", "https://dados.fortaleza.ce.gov.br/dataset/608636d3-f9ae-4e25-a41f-689eb8e6fc17/resource/aa5716a5-8b67-432b-ab32-142c4fb589bc/download/uaps-dados-cadastrais-20.06.2024.csv", "ckan_uaps_2024.csv", "nao confirmada (dados.fortaleza.ce.gov.br)"),
    ("ckan_xiringadores", "https://dados.fortaleza.ce.gov.br/dataset/a2238b7b-b95a-4168-a556-9a4e767f088b/resource/07234eda-3062-4563-b09f-61882a04f45c/download/xiringadores.geojson", "ckan_xiringadores.geojson", "nao confirmada (dados.fortaleza.ce.gov.br)"),
    # Mapa Cultural do Ceara (Secult-CE)
    ("mapacultural_for", "https://mapacultural.secult.ce.gov.br/api/space/find?@select=id,name,type,En_Bairro,En_Municipio,horario,acessibilidade,public,location,site,updateTimestamp&En_Municipio=EQ(Fortaleza)&@limit=2000", "mapacultural_fortaleza.json", "nao confirmada (Mapa Cultural CE / Secult-CE)"),
    # PNCP - Credenciamento 010/2024 (150 xiringadores)
    ("pncp_xir_compra", "https://pncp.gov.br/api/consulta/v1/orgaos/07954605000160/compras/2024/569", "pncp_xiringadores_compra.json", "ato oficial (PNCP / Lei 14.133/2021)"),
    ("pncp_xir_arquivos", "https://pncp.gov.br/api/pncp/v1/orgaos/07954605000160/compras/2024/569/arquivos", "pncp_xiringadores_arquivos.json", "ato oficial (PNCP / Lei 14.133/2021)"),
    ("pncp_xir_itens", "https://pncp.gov.br/api/pncp/v1/orgaos/07954605000160/compras/2024/569/itens", "pncp_xiringadores_itens.json", "ato oficial (PNCP / Lei 14.133/2021)"),
    ("pncp_xir_deserto_pdf", "https://pncp.gov.br/pncp-api/v1/orgaos/07954605000160/compras/2024/569/arquivos/6", "pncp_xiringadores_deserto.pdf", "ato oficial (PNCP / CLFOR)"),
    # SAPL CMFor 2026
    ("sapl_2026_hidratacao", "https://sapl.fortaleza.ce.leg.br/api/materia/materialegislativa/?ano=2026&ementa__icontains=hidrata%C3%A7%C3%A3o", "sapl_2026_hidratacao.json", "ato oficial (SAPL CMFor)"),
    ("sapl_2026_bebedouro", "https://sapl.fortaleza.ce.leg.br/api/materia/materialegislativa/?ano=2026&ementa__icontains=bebedouro", "sapl_2026_bebedouro.json", "ato oficial (SAPL CMFor)"),
    ("sapl_2026_xiringador", "https://sapl.fortaleza.ce.leg.br/api/materia/materialegislativa/?ementa__icontains=xiringador", "sapl_2026_xiringador.json", "ato oficial (SAPL CMFor)"),
    # Balneabilidade 2026 via imprensa (Semace bloqueia com HTTP 403)
    ("baln_blogdoeliomar", "https://blogdoeliomar.com/wp-json/wp/v2/posts?search=balneabilidade+Fortaleza&after=2026-01-01T00:00:00&per_page=50&_fields=id,date,title,link,content", "baln_blogdoeliomar_2026.json", "imprensa; uso interno e citacao curta com fonte"),
    ("baln_oestadoce", "https://oestadoce.com.br/wp-json/wp/v2/posts?search=balneabilidade+Fortaleza&after=2026-01-01T00:00:00&per_page=50&_fields=id,date,title,link,content", "baln_oestadoce_2026.json", "imprensa; uso interno e citacao curta com fonte"),
    ("baln_ibandce", "https://ibandce.com.br/wp-json/wp/v2/posts?search=balneabilidade+Fortaleza&after=2026-01-01T00:00:00&per_page=50&_fields=id,date,title,link,content", "baln_ibandce_2026.json", "imprensa; uso interno e citacao curta com fonte"),
    # Amostra de sites oficiais para auditoria de cadastro (>=15 equipamentos)
    ("audit_bece_home", "https://bece.cultura.ce.gov.br/", "audit_bece_home.html", "nao confirmada (site oficial BECE)"),
    ("audit_bece_dez", "https://bece.cultura.ce.gov.br/bece-tera-horario-de-funcionamento-especial-em-dezembro/", "audit_bece_dez.html", "nao confirmada (site oficial BECE)"),
    ("audit_pinacoteca", "https://pinacotecadoceara.org.br/", "audit_pinacoteca.html", "nao confirmada (site oficial Pinacoteca)"),
    ("audit_mis", "https://mis-ce.org.br/", "audit_mis.html", "nao confirmada (site oficial MIS-CE)"),
    ("audit_mauc", "https://mauc.ufc.br/pt/", "audit_mauc.html", "nao confirmada (site oficial MAUC/UFC)"),
    ("audit_memorial_mpce", "https://memorial.mpce.mp.br/", "audit_memorial_mpce.html", "nao confirmada (site oficial MPCE)"),
    ("audit_cineteatro", "https://www.cineteatrosaoluiz.com.br/", "audit_cineteatro.html", "nao confirmada (site oficial Cineteatro Sao Luiz)"),
    ("audit_cja_ufc", "https://casajosedealencar.ufc.br/pt/", "audit_cja_ufc.html", "nao confirmada (site oficial Casa de Jose de Alencar/UFC)"),
    ("audit_bib_ufc", "https://biblioteca.ufc.br/pt/horarios-de-funcionamento/", "audit_bib_ufc.html", "nao confirmada (site oficial SiBi/UFC)"),
    ("audit_dragaodomar", "https://www.dragaodomar.org.br/espacos", "audit_dragaodomar.html", "nao confirmada (site oficial Dragao do Mar)"),
    ("audit_ccbj", "https://ccbj.org.br/", "audit_ccbj.html", "nao confirmada (site oficial CCBJ)"),
    ("audit_ccbnb", "https://www.bnb.gov.br/espaco-cultural-fortaleza", "audit_ccbnb.html", "nao confirmada (site oficial BNB)"),
    ("audit_ifce_memorial", "https://ifce.edu.br/memorial", "audit_ifce_memorial.html", "nao confirmada (site oficial IFCE)"),
    ("audit_porto_iracema", "https://portoiracemadasartes.org.br/", "audit_porto_iracema.html", "nao confirmada (site oficial Porto Iracema)"),
    ("audit_tupa_ufc", "https://teatrouniversitario.ufc.br/", "audit_tupa_ufc.html", "nao confirmada (site oficial TUPA/UFC)"),
    ("audit_dragaodomar_func", "https://dragaodomar.org.br/funcionamento/", "audit_dragaodomar_func.html", "nao confirmada (site oficial Dragao do Mar)"),
    ("audit_dragaodomar_bib", "https://dragaodomar.org.br/biblioteca-leonilson/", "audit_dragaodomar_bib.html", "nao confirmada (site oficial Dragao do Mar)"),
    ("audit_porto_exp", "https://portoiracemadasartes.org.br/expediente/", "audit_porto_exp.html", "nao confirmada (site oficial Porto Iracema)"),
    ("audit_porto_bib", "https://portoiracemadasartes.org.br/biblioteca-porto-iracema/", "audit_porto_bib.html", "nao confirmada (site oficial Porto Iracema)"),
    ("audit_ccbj_bib", "https://ccbj.org.br/acao-cultural/nossa-biblioteca/", "audit_ccbj_bib.html", "nao confirmada (site oficial CCBJ)"),
    ("audit_ccbj_contato", "https://ccbj.org.br/sobre-nos/contato/", "audit_ccbj_contato.html", "nao confirmada (site oficial CCBJ)"),
    ("audit_tupa_contato", "https://teatrouniversitario.ufc.br/pt/endereco-e-telefone/", "audit_tupa_contato.html", "nao confirmada (site oficial TUPA/UFC)"),
    # Segunda rodada (horarios, fechamentos, pontos de agua)
    ("w_cuca_servico", "https://catalogodeservicos.fortaleza.ce.gov.br/categoria/juventude/servico/258", "w_cuca_servico.html", "nao confirmada (site oficial)"),
    ("w_cuca_novembro", "https://www.fortaleza.ce.gov.br/noticias/rede-cuca-abre-mais-de-8-mil-vagas-para-cursos-e-esportes-em-novembro", "w_cuca_novembro.html", "nao confirmada (site oficial)"),
    ("w_cuca_agosto", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-oferta-quase-7-mil-vagas-gratuitas-para-cursos-e-atividades-da-rede-cuca-em-agosto", "w_cuca_agosto.html", "nao confirmada (site oficial)"),
    ("w_cuca_agosto26", "https://www.opovo.com.br/noticias/fortaleza/2026/08/05/rede-cuca-abre-mais-de-10-mil-vagas-para-cursos-em-agosto.html", "w_cuca_agosto26.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_feriado_20nov", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-informa-funcionamento-dos-servicos-publicos-no-feriado-de-20-de-novembro-dia-da-consciencia-negra", "w_feriado_20nov.html", "nao confirmada (site oficial)"),
    ("w_passare_entrega", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-entrega-parque-ambiental-do-passare-no-mes-do-aniversario-da-capital", "w_passare_entrega.html", "nao confirmada (site oficial)"),
    ("w_passare_lazer", "https://www.fortaleza.ce.gov.br/noticias/parque-ecologico-do-passare-se-consolida-como-espaco-de-lazer-em-fortaleza", "w_passare_lazer.html", "nao confirmada (site oficial)"),
    ("w_cidade_crianca", "https://www.fortaleza.ce.gov.br/noticias/cidade-da-crianca-oferece-programacao-especial-aos-domingos", "w_cidade_crianca.html", "nao confirmada (site oficial)"),
    ("w_cidade_crianca_dn", "https://diariodonordeste.verdesmares.com.br/verso/cidade-da-crianca-vira-um-dos-melhores-destinos-de-lazer-para-familias-em-fortaleza-1.3683869", "w_cidade_crianca_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_rachel", "https://visit-fortaleza.com/experiencias/parque-rachel-de-queiroz/", "w_rachel.html", "nao confirmada (Visit Fortaleza)"),
    ("w_coco_visit", "https://visit-fortaleza.com/experiencias/parque-do-coco/", "w_coco_visit.html", "nao confirmada (Visit Fortaleza)"),
    ("w_conexao085", "https://conexao085.com.br/parques-urbanos-em-fortaleza-sao-opcao-para-quem-busca-lazer-e-contato-com-a-natureza/", "w_conexao085.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_coco_nov26", "https://mais.opovo.com.br/jornal/farol/2026/11/30/calor-e-ferias-parque-do-coco-atrai-pais-e-criancas-em-meio-a-onda-de-calor-em-fortaleza.html", "w_coco_nov26.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_dolor_opovo", "https://www.opovo.com.br/vidaearte/2026/11/08/biblioteca-dolor-barreira-fecha-para-reforma-e-obras-devem-comecar-so-em-2027.html", "w_dolor_opovo.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_dolor_dez", "https://www.opovo.com.br/vidaearte/2026/12/07/obra-da-biblioteca-dolor-barreira-comeca-no-1-semestre-de-2027.html", "w_dolor_dez.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_dolor_dn", "https://diariodonordeste.verdesmares.com.br/ceara/acervo-da-biblioteca-dolor-barreira-sera-transferido-para-escola-de-musica-durante-reforma-1.3760971", "w_dolor_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_museuceara_dez", "https://www.opovo.com.br/vidaearte/2026/12/10/com-obra-finalizada-museu-do-ceara-aguarda-previsao-de-retorno.html", "w_museuceara_dez.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_expos_dez26", "https://www.opovo.com.br/noticias/especialpublicitario/culturaemmovimento/2026/12/25/arte-em-movimento-confira-dicas-de-exposicoes-gratuitas-para-visitar-em-fortaleza.html", "w_expos_dez26.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_museus_dn", "https://diariodonordeste.verdesmares.com.br/ceara/fortaleza-reune-museus-com-exposicoes-acervos-variados-e-experiencias-culturais-1.3786899", "w_museus_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_xir_opovo24", "https://www.opovo.com.br/noticias/fortaleza/2024/11/19/prefeitura-diz-que-xiringados-foram-retirados-para-nova-licitacao-avaliada-em-rs-16-milhoes.html", "w_xir_opovo24.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_xir_dn24", "https://diariodonordeste.verdesmares.com.br/ceara/xiringadores-sao-removidos-das-ruas-de-fortaleza-e-prefeitura-quer-pagar-r-163-milhoes-em-novos-1.3584483", "w_xir_dn24.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_xir_portalin", "https://www.portalin.com.br/in-connection/sarto-anuncia-instalacao-de-quatro-novos-xiringadores-e-plantio-de-arvores-na-malha-cicloviaria/", "w_xir_portalin.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_beb_opovo_dez", "https://www.opovo.com.br/noticias/politica/2026/12/16/pe-julio-lancellotti-pede-e-fortaleza-aprova-bebedouros-publicos.html", "w_beb_opovo_dez.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_beb_corredores", "https://mais.opovo.com.br/jornal/cidades/2026/12/07/fortaleza-tera-corredores-verdes-em-quatro-avenidas-em-2027-veja-quais.html", "w_beb_corredores.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_beb_dombosco", "https://fmdombosco.com/2026/12/08/fortaleza-tera-corredores-verdes-em-quatro-avenidas-a-partir-do-proximo-ano-afirma-evandro-leitao/", "w_beb_dombosco.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_paradinha1", "https://www.fortaleza.ce.gov.br/noticias/prefeito-evandro-leitao-inaugura-primeira-paradinha-ponto-de-apoio-a-motoristas-por-aplicativo-no-bairro-papicu", "w_paradinha1.html", "nao confirmada (site oficial)"),
    ("w_paradinha2", "https://www.fortaleza.ce.gov.br/noticias/aviso-de-pauta-prefeito-evandro-leitao-e-99-inauguram-segunda-paradinha-para-trabalhadores-de-aplicativos-em-fortaleza", "w_paradinha2.html", "nao confirmada (site oficial)"),
    ("w_paradinha_dn", "https://diariodonordeste.verdesmares.com.br/ceara/veja-como-e-a-paradinha-espaco-de-descanso-para-motoristas-e-entregadores-de-app-em-fortaleza-1.3728235", "w_paradinha_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_calor_dn", "https://diariodonordeste.verdesmares.com.br/ceara/fortaleza-esta-preparada-para-o-calor-extremo-veja-iniciativas-previstas-e-ja-em-acao-1.3778495", "w_calor_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_viladasartes", "https://www.viladasartesfortaleza.com.br/", "w_viladasartes.html", "nao confirmada (site oficial)"),
    ("w_belchior", "https://centroculturalbelchior.com/", "w_belchior.html", "nao confirmada (site oficial)"),
    ("w_portodragao", "https://hubportodragao.cultura.ce.gov.br/", "w_portodragao.html", "nao confirmada (site oficial)"),
    ("w_estacao", "https://www.institutomirante.org/estacao-das-artes/", "w_estacao.html", "nao confirmada (site oficial)"),
    ("w_kuya", "https://www.institutomirante.org/kuya/", "w_kuya.html", "nao confirmada (site oficial)"),
    ("w_bnb_cultura", "https://www.bnb.gov.br/cultura", "w_bnb_cultura.html", "nao confirmada (site oficial)"),
    ("w_sema_coco", "https://www.sema.ce.gov.br/parque-estadual-do-coco/", "w_sema_coco.html", "nao confirmada (site oficial)"),
    ("w_cfo", "http://formacaoolimpica.org.br", "w_cfo.html", "nao confirmada (site oficial)"),
    ("w_catalogo_bibliotecas", "https://catalogodeservicos.fortaleza.ce.gov.br/categoria/cultura", "w_catalogo_bibliotecas.html", "nao confirmada (site oficial)"),
    ("w_secult_equip", "https://www.secult.ce.gov.br/equipamentos-culturais/", "w_secult_equip.html", "nao confirmada (site oficial)"),
    ("w_malce", "https://www.al.ce.gov.br/paginas/memorial-deputado-pontes-neto-malce", "w_malce.html", "nao confirmada (site oficial)"),
    ("w_bib_municipais", "https://catalogodeservicos.fortaleza.ce.gov.br/categoria/cultura/servico/390", "w_bib_municipais.html", "nao confirmada (site oficial)"),
    ("w_cuca_barra_mapa", "https://mapacultural.secult.ce.gov.br/espaco/49/", "w_cuca_barra_mapa.html", "nao confirmada (Mapa Cultural CE)"),
    ("w_emergencia_dn", "https://diariodonordeste.verdesmares.com.br/ceara/fortaleza-atinge-nivel-de-emergencia-ao-registrar-calor-acima-de-41c-neste-sabado-26-1.3814307", "w_emergencia_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_postos_natal_dn", "https://diariodonordeste.verdesmares.com.br/ceara/veja-quais-postos-de-saude-estarao-abertos-durante-o-natal-em-fortaleza-1.3814235", "w_postos_natal_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_postos_natal_an", "https://anoticiadoceara.com.br/fortaleza-tera-funcionamento-especial-nos-postos-de-saude-durante-o-natal/", "w_postos_natal_an.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_cristina_mapa", "https://mapacultural.secult.ce.gov.br/espaco/8175/", "w_cristina_mapa.html", "nao confirmada (Mapa Cultural CE)"),
    ("w_herbenia_mapa", "https://mapacultural.secult.ce.gov.br/espaco/8174/", "w_herbenia_mapa.html", "nao confirmada (Mapa Cultural CE)"),
    ("w_infancia_nov", "https://grupoportaldenoticias.com.br/cultura-e-infancia-leva-arte-imaginacao-e-experiencias-culturais-a-diferentes-espacos-da-capital/", "w_infancia_nov.html", "imprensa; uso interno e citacao curta com fonte"),
    ("w_uni_pinacoteca_fim", "https://pinacotecadoceara.org.br/?s=funcionamento", "w_uni_pinacoteca_fim.html", "nao confirmada (site oficial Pinacoteca)"),
    ("w_dragao_noticias", "https://www.dragaodomar.org.br/noticias", "w_dragao_noticias.html", "nao confirmada (site oficial Dragao do Mar)"),
    ("w_natal_pmf", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-informa-o-funcionamento-dos-servicos-no-feriado-do-natal-24-a-27-12", "w_natal_pmf.html", "nao confirmada (site oficial)"),
    ("w_finados_pmf", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-informa-funcionamento-dos-servicos-publicos-durante-ponto-facultativo-do-dia-do-servidor-30-10-e-feriado-de-finados-2-11", "w_finados_pmf.html", "nao confirmada (site oficial)"),
    ("w_carnaval_pmf", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-anuncia-funcionamento-dos-orgaos-publicos-durante-o-carnaval-2026", "w_carnaval_pmf.html", "nao confirmada (site oficial)"),
    ("w_corpus_pmf", "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-divulga-funcionamento-dos-orgaos-e-servicos-publicos-para-o-feriado-de-corpus-christi-4-6", "w_corpus_pmf.html", "nao confirmada (site oficial)"),
    ("w_pinacoteca4anos", "https://pinacotecadoceara.org.br/pinacoteca-do-ceara-completa-4-anos-de-funcionamento-com-20-exposicoes-realizadas-e-a-marca-de-mais-de-345-mil-visitantes/", "w_pinacoteca4anos.html", "nao confirmada (site oficial Pinacoteca)"),
    ("w_pouso", "https://pinacotecadoceara.org.br/?s=pouso+do+trabalhador", "w_pouso.html", "nao confirmada (site oficial Pinacoteca)"),
    ("w_mis_noticias", "https://mis-ce.org.br/?s=funcionamento", "w_mis_noticias.html", "nao confirmada (site oficial MIS-CE)"),
    ("w_almoco_dn", "https://diariodonordeste.verdesmares.com.br/verso/espacos-do-centro-oferecem-arte-na-hora-do-almoco-para-atrair-trabalhadores-1.3711106", "w_almoco_dn.html", "imprensa; uso interno e citacao curta com fonte"),
    # Correcao depois da auditoria: Caixa Cultural e museus privados gratuitos
    ("c_caixa_cultural", "https://www.caixacultural.gov.br/Paginas/Fortaleza.aspx", "c_caixa_cultural.html", "nao confirmada (site oficial)"),
    ("c_museu_fotografia", "https://museudafotografia.com.br/", "c_museu_fotografia.html", "nao confirmada (site oficial)"),
    ("c_mfeq_gcmais", "https://gcmais.com.br/noticias/2026/11/11/fortaleza-ganha-museu-gratuito-com-obras-de-picasso-dali-e-monet", "c_mfeq_gcmais.html", "imprensa; uso interno e citacao curta com fonte"),
    ("c_mfeq_melhores", "https://www.melhoresdestinos.com.br/fortaleza-museu-fundacao-edson-queiroz-gratis.html", "c_mfeq_melhores.html", "imprensa; uso interno e citacao curta com fonte"),
    # Conferencia de bloqueio da Semace (registrado sem contornar)
    ("check_semace_403", "https://www.ce.gov.br/semace/boletim-de-balneabilidade/", "check_semace_403.html", "bloqueio HTTP 403; nao contornado"),
]


def main() -> None:
    import sys

    only_missing = "--only-missing" in sys.argv
    ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    last_host: dict[str, float] = {}
    existing: dict[str, dict] = {}
    mpath = OUT_DIR / "manifesto.json"
    if only_missing and mpath.exists():
        for rec in json.loads(mpath.read_text(encoding="utf-8"))["coletas"]:
            existing[rec["id"]] = rec
    manifest: list[dict] = []

    with httpx.Client(headers=HEADERS, follow_redirects=True, timeout=30.0, verify=ctx) as client:
        for item_id, url, fname, lic in TARGETS:
            fpath = RAW_DIR / fname
            if only_missing and item_id in existing and fpath.exists() and fpath.stat().st_size > 0:
                manifest.append(existing[item_id])
                continue
            host = urlparse(url).netloc
            min_gap = 10.5 if "dados.fortaleza.ce.gov.br" in host else 1.2
            if host in last_host:
                wait = min_gap - (time.time() - last_host[host])
                if wait > 0:
                    time.sleep(wait)
            last_host[host] = time.time()

            status = None
            err = None
            content = b""
            for attempt in range(3):
                try:
                    r = client.get(url)
                    status = r.status_code
                    content = r.content
                    if status < 500:
                        break
                except Exception as exc:
                    err = f"{type(exc).__name__}: {exc}"
                time.sleep(1.5)

            sha = None
            if content:
                fpath.write_bytes(content)
                sha = hashlib.sha256(content).hexdigest()

            rec = {
                "id": item_id,
                "url": url,
                "data_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "http": status,
                "bytes": len(content),
                "sha256": sha,
                "arquivo": f"raw/{fname}" if content else None,
                "licenca": lic,
                "erro": err,
            }
            manifest.append(rec)
            print(f"[{item_id:22s}] HTTP={status} bytes={len(content):7d} err={err}")

    # Coordenadas buscadas no OpenStreetMap em 29/12/2026 (14 consultas, uma por vez)
    osm = RAW_DIR / "osm_nominatim.json"
    if osm.exists():
        manifest.append({"id": "osm_nominatim", "url": "https://nominatim.openstreetmap.org/search", "data_utc": "2026-12-30", "http": 200,
                         "bytes": osm.stat().st_size, "sha256": hashlib.sha256(osm.read_bytes()).hexdigest(),
                         "arquivo": "raw/osm_nominatim.json", "licenca": "ODbL (OpenStreetMap)", "erro": None})
    (OUT_DIR / "manifesto.json").write_text(
        json.dumps({"modelos": MODELOS, "coletas": manifest}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nManifesto gravado em {OUT_DIR / 'manifesto.json'} ({len(manifest)} itens)")


if __name__ == "__main__":
    main()

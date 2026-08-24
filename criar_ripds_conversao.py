#!/usr/bin/env python3
"""
Criar RIPDs de exemplo diretamente no banco (sem passar pelo web UI).

Vincula aos atividades existentes e deixa em "rascunho" com:
- justificativa do gatilho
- critérios de risco identificados
- fatores de risco no JSON
- snapshot + versão 1.0 registrada
"""

import sqlite3
import json
import sys

DB = "ropa.db"

def get_conn():
    return sqlite3.connect(DB)

def criar_ripd(atividade_id, override_titulo=None, override_justificativa=None,
               alto_risco=True, criterio_geral=None, criterio_especifico=None,
               fatores=None, descricao_ocup=None):
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM atividades WHERE id=?", (atividade_id,)).fetchone()
        if not row:
            print(f"ERRO: atividade {atividade_id} não encontrada")
            return
        atividade = dict(zip([d[1] for d in conn.execute("PRAGMA table_info(atividades)").fetchall()], row))
        nome = atividade["nome_atividade"]

        # Já existe RIPD pra essa atividade?
        exist = conn.execute("SELECT id FROM ripds WHERE atividade_id=? LIMIT 1", (atividade_id,)).fetchone()
        if exist:
            print(f"Já existe RIPD para atividade {atividade_id} (id={exist[0]}). Pulando.")
            return

        # Justificativa padrão
        just = override_justificativa or (
            "RIPD recomendado conforme Res. CD/ANPD nº 2/2022, art. 4º, "
            "e boa prática PPSI 2.0 (controle 23.3): indicação de alto risco identificada "
            "pelo módulo de gatilhos do ROPA."
        )

        titulo = override_titulo or f"RIPD – {nome}"

        # Critério geral específico
        if criterio_geral is None:
            if atividade.get("dados_sensiveis") == "Sim" or atividade.get("tipos_dados_sensiveis"):
                criterio_geral = "direitos_fundamentais"
            else:
                criterio_geral = "larga_escala" if atividade.get("titulares_estimativa") else ""

        if criterio_especifico is None:
            if atividade.get("dados_sensiveis") == "Sim" or atividade.get("tipos_dados_sensiveis"):
                criterio_especifico = "dados_sensiveis_vulneraveis"
            else:
                criterio_especifico = "tecnologias_emergentes" if atividade.get("tecnologias_emergentes") else "vigilancia" if atividade.get("vigilancia_zonas_publicas") else "decisoes_automatizadas"

        if fatores is None:
            fatores = [criterio_geral, criterio_especifico]

        # Descrição das operações (nativa do ROPA)
        if descricao_ocup is None:
            descricao_ocup = (
                (atividade.get("fluxo_tratamento") or "") + "\n\n"
                + ("Finalidade: " + (atividade.get("finalidade") or "") + "\n") +
                ("Base legal: " + (atividade.get("base_legal") or "") + "\n") +
                ("Previsão normativa: " + (atividade.get("previsao_normativa") or "") + "\n") +
                ("Local de armazenamento: " + (atividade.get("local_armazenamento") or "") + "\n") +
                ("Prazo de retenção: " + (atividade.get("prazo_retencao") or "") + "\n") +
                ("Eliminação/destinação: " + (atividade.get("eliminacao_destinacao") or "") + "\n")
            )

        # INSERT ripds
        cur = conn.execute("""
            INSERT INTO ripds (atividade_id, titulo, situacao, versao, justificativa,
               criterio_geral, criterio_especifico, fatores_risco, alto_risco,
               descricao_operacoes)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (
            atividade_id,
            titulo,
            "rascunho",
            "1.0",
            just,
            criterio_geral,
            criterio_especifico,
            json.dumps(fatores, ensure_ascii=False),
            1 if alto_risco else 0,
            descricao_ocup,
        ))
        ripd_id = cur.lastrowid

        # Snapshot da versão 1.0
        snap_row = conn.execute("SELECT * FROM ripds WHERE id=?", (ripd_id,)).fetchone()
        snap = dict(zip([d[0] for d in conn.execute("PRAGMA table_info(ripds)").fetchall()], snap_row))
        conn.execute("""
            INSERT INTO versoes_ripd (ripd_id, versao, sintese, responsavel, snapshot)
            VALUES (?,?,?,?,?)
        """, (
            ripd_id,
            "1.0",
            "v1.0 – criação do RIPD a partir do gatilho do ROPA",
            "Encarregado de Proteção de Dados (preenchimento inicial)",
            json.dumps(snap, ensure_ascii=False),
        ))

        conn.commit()
        print(f"OK: RIPD #{ripd_id} criado para atividade #{atividade_id} ({nome})")
        print(f"   Título: {titulo}")
        print(f"   Situação: rascunho | Versão: 1.0 | Alto risco: {alto_risco}")
        print(f"   Critério geral: {criterio_geral}")
        print(f"   Critério específico: {criterio_especifico}")
        print(f"   Fatores: {', '.join(fatores)}")
        return ripd_id
    except Exception as e:
        print(f"ERRO na atividade {atividade_id}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    print("=" * 60)
    print("Criando RIPDs de exemplo no banco do RoPA")
    print("=" * 60)
    print()

    # 1. Controle de Acesso às Dependências (ID 4) — alto risco, dados sensíveis (biometria)
    print("▶ RIPD para Atividade #4: Controle de Acesso às Dependências")
    criar_ripd(
        4,
        alto_risco=True,
        criterio_geral="direitos_fundamentais",
        criterio_especifico="dados_sensiveis_vulneraveis",
        fatores=["direitos_fundamentais", "dados_sensiveis_vulneraveis"],
        override_justificativa=(
            "RIPD obrigatório (Res. CD/ANPD nº 2/2022, art. 4º, inciso II): "
            "tratamento que afeta significativamente direitos e liberdades fundamentais dos titulares, "
            "por utilização de dados sensíveis (biometria facial e digital – Art. 5º, II LGPD) "
            "em sistema de controle de acesso biométrico das dependências. "
            "Critério geral atendido (direitos_fundamentais) + critério específico atendido "
            "(dados_sensiveis_vulneraveis). Além disso, técnicas de vigilância por imagem e registro "
            "de localização Being avaliadas pelo sistema."
        ),
    )
    print()

    # 2. Atendimento ao Cidadão (ID 3) — larga escala, RIPD recomendado
    print("▶ RIPD para Atividade #3: Atendimento ao Cidadão (Protocolo e Ouvidoria)")
    criar_ripd(
        3,
        alto_risco=False,  # Não é alto risco formal, mas RIPD recomendado pela boa prática
        criterio_geral="larga_escala",
        criterio_especifico="tecnologias_emergentes",
        fatores=["larga_escala", "tecnologias_emergentes"],
        override_justificativa=(
            "RIPD recomendado pela boa prática do Guia PPSI 2.0 (controle 23.3): "
            "tratamento em larga escala (estimativa ≥ 9.500 titulares ao ano: cidadãos, manifestantes, "
            "solicitantess de informação) via sistema de protocolo e ouvidoria com automação de rotinas. "
            "Ainda não preenche o limiar formal de alto risco da Res. CD/ANPD nº 2/2022, art. 4º, "
            "mas a análise de impacto é recomendada pela relevância do volume e pelo uso de sistemas "
            "de automação na tramitação das manifestações."
        ),
        descricao_ocup=(
            "Finalidade: Registro e tramitação de manifestações, solicitações e pedidos de informação dos cidadãos\n"
            "Base legal: Execução de políticas públicas (Art. 7º, III LGPD)\n"
            "Previsão normativa: Lei 12.527/2011 (LAI); Lei 13.460/2017 (simplificação); Lei 13.709/2018, art. 7º, III\n"
            "Local de armazenamento: Sistema de protocolo e ouvidoria (ambiente corporativo)\n"
            "Prazo de retenção: Prazo legal de guarda documentos administrativos, conforme normas internas\n"
            "Eliminação/destinação: Eliminação após prazo legal de guarda documental\n"
            "Fluxo de tratamento: Registro da manifestação no sistema de protocolo → tramitação interna para resposta → retenção pelo prazo de guarda documental → eliminação após prazo\n"
            "Operadores: Fornecedor do sistema de protocolo (operador sob contrato)\n"
            "Compartilhamento: Áreas internas responsáveis pela resposta; ouvidoria\n"
            "Dados sensíveis: Não\n"
            "Estimativa de titulares: Cidadãos/solicitantes: 8.000; Manifestantes: 1.500"
        ),
    )
    print()

    print("=" * 60)
    print("Resumo final")
    print("=" * 60)
    conn = get_conn()
    count = conn.execute("SELECT COUNT(*) FROM ripds").fetchone()[0]
    print(f"Total de RIPDs no banco: {count}")
    rows = conn.execute("SELECT id, atividade_id, titulo, situacao, versao, alto_risco FROM ripds ORDER BY id").fetchall()
    for r in rows:
        print(f"  RIPD #{r[0]} → Atv #{r[1]} | {r[2]} | {r[3]} | v{r[4]} | alto_risco={r[5]}")
    conn.close()

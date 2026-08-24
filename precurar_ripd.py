#!/usr/bin/env python3
"""
Preencher os campos restantes dos RIPDs de exemplo:
- RIPD #1: Controle de Acesso (em_revisao, v2.0, alto_risco=1)
- RIPD #2: Atendimento ao Cidadão (rascunho, v1.0, alto_risco=0)
"""

import sqlite3
import json

DB = "ropa.db"

def atualizar_ripd(ripd_id, updates):
    conn = sqlite3.connect(DB)
    try:
        cols = [d[1] for d in conn.execute("PRAGMA table_info(ripds)").fetchall()]
        row = conn.execute("SELECT * FROM ripds WHERE id=?", (ripd_id,)).fetchone()
        if not row:
            print(f"ERRO: RIPD #{ripd_id} não encontrado")
            return
        d = dict(zip(cols, row))
        print(f"Atualizando RIPD #{ripd_id} ({d['titulo']})...")
        set_clause = ", ".join(f"{k}=:{k}" for k in updates)
        updates["id"] = ripd_id
        conn.execute(f"UPDATE ripds SET {set_clause} WHERE id=:id", updates)
        conn.commit()
        print(f"  OK: RIPD #{ripd_id} atualizado")
        for k, v in updates.items():
            if k != "id":
                print(f"    {k}: {v}")
    except Exception as e:
        print(f"ERRO: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

# ── RIPD #1: Controle de Acesso às Dependências ──────────────────────────────
atualizar_ripd(1, {
    "principios": json.dumps({
        "finalidade": "Finalidade (art. 6º, I): o tratamento tem finalidade legítima e explícita — segurança patrimonial e controle de acesso às dependências da Organização. Não há tratamento secundário não declarado.",
        "adequacao": "Adequação (art. 6º, II): a coleta de dados biométricos é adequada ao fim declarado, uma vez que a biometria é o método técnico adotado pelo sistema de controle de acesso, e não há alternativa menos invasiva viável para credenciamento individual.",
        "necessidade": "Necessidade (art. 6º, III): o tratamento é necessário para o controle de acesso individualizado de colaboradores, visitantes e prestadores, assegurando a segurança das dependências. Somente dados estritamente necessários ao credenciamento são coletados.",
        "livre_acesso": "Livre acesso (art. 6º, IV): os titulares têm acesso aos seus próprios registros de acesso mediante solicitação formal ao encarregado de proteção de dados, nos termos do art. 18, II, LGPD.",
        "qualidade_dados": "Qualidade dos dados (art. 6º, V): os dados biométricos e de acesso são mantidos com precisão e atualizados em tempo real pelo sistema de controle; inconsistências são corrigidas mediante solicitação do titular.",
        "transparencia": "Transparencia (art. 6º, VI): o titular é informado, no momento do credenciamento, sobre a finalidade, a base legal, a retenção e os destinatários dos dados, conforme art. 7º, II, LGPD.",
        "seguranca": "Segurança (art. 6º, VII): o sistema de controle de acesso adota criptografia de dados biométricos em repouso e em trânsito, controle de acesso físico à sala de monitoramento e registro de auditoria de todos os acessos ao sistema.",
        "prevencao": "Prevencao (art. 6º, VIII): medidas preventivas contra acessos não autorizados, como segregação de ambientes, autenticação multifator para administradores do sistema e monitoramento contínuo de incidentes.",
        "nao_discriminacao": "Nao_discriminacao (art. 6º, IX): o sistema de biometria é configurado para não discriminatory exclusion — titulares com deficiência sensorial ou motora seguem procedimento alternativo de acesso mediante autorização da unidade de segurança.",
        "responsabilizacao": "Responsabilizacao e prestacao de contas (art. 6º, X): a Organização mantém registro de auditoria de todos os acessos ao sistema de controle, com retenção mínima de 5 anos, e pode demonstrar a cadeia de responsabilidade em caso de incidente."
    }, ensure_ascii=False),
    "direitos_titulares": json.dumps({
        "confirmacao": "Confirmação de tratamento (art. 18, I): o titular pode confirmar o tratamento solicitando ao encarregado (DPO) a confirmação escrita do tratamento, com resposta em até 15 dias.",
        "acesso": "Acesso aos dados (art. 18, II): o titular tem acesso aos registros de acesso individuais mediante solicitação formal; o sistema de controle disponibiliza extrato de acessos nos últimos 30 dias.",
        "correcao": "Correcao de dados (art. 18, III): o titular pode solicitar a correção de dados relativos a ele incorretos ou incompletos; a correção é efetivada em até 5 dias úteis pelo sistema de controle.",
        "anonimizacao": "Anonimizacao/eliminacao (art. 18, IV): após o prazo de retenção (30 dias em sobrescrita contínua), os dados são eliminados por sobrescrita contínua; em caso de incidente, os dados são preservados até o encerramento da apuração e posteriormente eliminados.",
        "portabilidade": "Portabilidade (art. 18, V): o titular pode solicitar a portabilidade de seus dados de acesso para outro sistema ou órgão, em formato estruturado (JSON/CSV), mediante solicitação formal.",
        "informacao": "Informacao sobre compartilhamento (art. 18, VI): o titular é informado sobre quais áreas internas e autoridades policiais tiveram acesso aos seus dados em caso de incidente, mediante requisição formal.",
        "revogacao": "Revogacao de consentimento (art. 18, VIII): o consentimento não é a base legal predominante (legítimo interesse — Art. 7º, IX), portanto a revogação não aplica-se diretamente; contudo, o titular pode opinar contra o tratamento mediante solicitação fundamentada ao DPO.",
        "oposicao": "Oposicao a tratamento (art. 18, X): o titular pode se opor ao tratamento fundamentado em legítimo interesse mediante solicitação formal; a Organização analisará o caso e responderá dentro do prazo legal."
    }, ensure_ascii=False),
    "riscos": json.dumps([
        {"descricao": "Uso indevido de dados biométricos por administradores do sistema de controle de acesso", "impacto": "Alto", "probabilidade": "Baixa", "aceite": "Risco aceito com mitigação — acesso restrito a 3 administradores autorizados com MFA; auditoria de acessos"},
        {"descricao": "Falha no sistema de controle de acesso comprometendo a segurança das dependências", "impacto": "Alto", "probabilidade": "Baixa", "aceite": "Risco mitigado — sistema com redundância e fallback manual; plano de contingência testado semestralmente"},
        {"descricao": "Vazamento ou acesso não autorizado aos registros de acesso (quem entrou quando e onde)", "impacto": "Médio", "probabilidade": "Baixa", "aceite": "Risco mitigado — criptografia em repouso e trânsito; logs protegidos; segregação de ambientes"},
        {"descricao": "Dados biométricos irremediavelmente comprometidos (biometria é irrevogável)", "impacto": "Crítico", "probabilidade": "Muito baixa", "aceite": "Risco monitorado — biometria armazenada localmente e criptografada; em caso de comprometimento, os titulares serão.notifyados e o sistema reconfigurado"},
    ], ensure_ascii=False),
    "medidas_mitigacao": json.dumps([
        "Criptografia de dados biométricos em repouso (AES-256) e em trânsito (TLS 1.3)",
        "Controle de acesso físico à sala de monitoramento com badge biométrico + senha",
        "Autenticação multifator (MFA) para administradores do sistema de controle",
        "Registro de auditoria de todos os acessos ao sistema (quem, quando, o quê)",
        "Treinamento anual da equipe de segurança e administradores do sistema",
        "Política de retenção e eliminação documentada e cumprida (30 dias sobrescrita contínua)",
        "Contrato com o fornecedor do sistema com cláusulas de proteção de dados (operador — Art. 46 LGPD)",
        "Plano de resposta a incidentes com notificação ao DPO em até 24h",
        "Teste semestral de restauração de backup e verificação de integridade do sistema",
    ], ensure_ascii=False),
    "riscos_residuais": json.dumps([
        "Risco residual de acesso não autorizado pelo fornecedor externo (operador) — mitigado por contrato, auditoria e segregação de ambientes",
        "Risco residual de falha catastrófica do sistema biométrico (péssima calibração, falha de hardware) — mitigado por redundância e fallback manual de acesso",
    ], ensure_ascii=False),
    "restricoes_publicacao": json.dumps([
        "Versão integral do RIPD (com medidas de segurança detalhadas, arquitetura do sistema e controles de acesso) não pode ser publicada integralmente, pois contém informações sensíveis de segurança da Organização.",
        "Versão publicizável (ver link de exportação) com medidas genéricas e sem detalhes de implementação é a versão adequada para publicação em site e documentos de transparência.",
        "A versão publicizável deve ser revisada antes de cada publicação para assegurar que informações de segurança não foram inadvertidamente incluídas."
    ], ensure_ascii=False),
    "aprovado_por": "Encarregado de Proteção de Dados",
    "aprovado_em": "2026-08-17",
})

# ── RIPD #2: Atendimento ao Cidadão (Protocolo e Ouvidoria) ─────────────────
atualizar_ripd(2, {
    "principios": json.dumps({
        "finalidade": "Finalidade (art. 6º, I): o tratamento tem finalidade legítima e explícita — registro e tramitação de manifestações, solicitações e pedidos de informação dos cidadãos, em cumprimento da LAI e das políticas públicas da Organização.",
        "adequacao": "Adequacao (art. 6º, II): os dados coletados (nome, CPF, e-mail, telefone, conteúdo da manifestação) são adequados à finalidade de registro e resposta às manifestações; não há coleta desnecessária.",
        "necessidade": "Necessidade (art. 6º, III): é necessário identificar o titular para encaminhar a manifestação à área responsável e fornecer feedback; a identificação é mínima e proporcional.",
        "livre_acesso": "Livre acesso (art. 6º, IV): o titular pode acessar o status da sua manifestação e solicitar cópia dos dados através do sistema de protocolo, nos termos da LAI.",
        "qualidade_dados": "Qualidade dos dados (art. 6º, V): os dados são mantidos com precisão pelo sistema de protocolo; o titular pode solicitar correção de dados incorretos.",
        "transparencia": "Transparencia (art. 6º, VI): o titular é informado, no momento da manifestação, sobre a finalidade, a base legal e os destinatários dos dados, conforme art. 7º, II, LGPD e os termos de uso do sistema.",
        "seguranca": "Seguranca (art. 6º, VII): o sistema de protocolo adota controle de acesso por perfil, trilha de auditoria e criptografia em trânsito para proteger as manifestações.",
        "prevencao": "Prevencao (art. 6º, VIII): medidas preventivas contra acessos não autorizados, como segregação de ambientes, controle de acesso por perfil e monitoramento de incidentes.",
        "nao_discriminacao": "Nao_discriminacao (art. 6º, IX): o sistema de protocolo é acessível e não discrimina titulares por qualquer motivo; manifestações de pessoas com deficiência são atendidas nos mesmos termos.",
        "responsabilizacao": "Responsabilizacao e prestacao de contas (art. 6º, X): a Organização mantém trilha de auditoria de todas as manifestações e pode demonstrar a cadeia de responsabilidade da tramitação em caso de solicitação do titular."
    }, ensure_ascii=False),
    "direitos_titulares": json.dumps({
        "confirmacao": "Confirmação de tratamento (art. 18, I): o titular pode confirmar o tratamento solicitando ao sistema de protocolo a confirmação de que sua manifestação foi registrada e está sendo tramitada.",
        "acesso": "Acesso aos dados (art. 18, II): o titular tem acesso ao status da sua manifestação e aos dados registrados através do sistema de protocolo (protocolo de acesso LAI).",
        "correcao": "Correcao de dados (art. 18, III): o titular pode solicitar a correção de dados relativos a ele incorretos ou incompletos; a correção é efetivada em até 5 dias úteis pelo sistema de protocolo.",
        "anonimizacao": "Anonimizacao/eliminacao (art. 18, IV): após o prazo legal de guarda documental, os dados são eliminados pelo sistema de protocolo conforme as normas internas de destinação final.",
        "portabilidade": "Portabilidade (art. 18, V): o titular pode solicitar a portabilidade de seus dados para outro sistema ou órgão, em formato estruturado, mediante solicitação formal.",
        "informacao": "Informacao sobre compartilhamento (art. 18, VI): o titular é informado sobre quais áreas internas receberam sua manifestação para resposta.",
        "revogacao": "Revogacao de consentimento (art. 18, VIII): o consentimento não é a base legal (execução de políticas públicas — Art. 7º, III), portanto a revogação não aplica-se; o titular pode solicitar a eliminação dos dados após o atendimento.",
        "oposicao": "Oposicao a tratamento (art. 18, X): o titular pode se opor ao tratamento mediante solicitação fundamentada; a Organização analisará o caso considerando o interesse público da política."
    }, ensure_ascii=False),
    "riscos": json.dumps([
        {"descricao": "Vazamento de manifestações confidenciais contendo dados pessoais identificáveis", "impacto": "Alto", "probabilidade": "Baixa", "aceite": "Risco mitigado — controle de acesso por perfil; trilha de auditoria; sigilo das manifestações"},
        {"descricao": "Uso indevido dos dados para fins não declarados (ex.: marketing, cruzamento com outras bases)", "impacto": "Médio", "probabilidade": "Muito baixa", "aceite": "Risco mitigado — política de uso restrito; consentimento não aplicável; auditoria de uso"},
        {"descricao": "Falha no sistema de protocolo comprometendo o acesso cidadão", "impacto": "Médio", "probabilidade": "Baixa", "aceite": "Risco mitigado — redundância do sistema; plano de contingência; suporte ao cidadão"},
    ], ensure_ascii=False),
    "medidas_mitigacao": json.dumps([
        "Controle de acesso por perfil no sistema de protocolo (penas de acesso restritas)",
        "Trilha de auditoria de todas as visualizações e alterações de manifestações",
        "Sigilo das manifestações sensíveis (queixas, denúncias) mantido por política interna",
        "Treinamento anual da equipe de atendimento sobre proteção de dados",
        "Política de retenção e eliminação documentada (prazo legal de guarda documental)",
        "Criptografia em trânsito para comunicação entre cliente e servidor do sistema",
        "Contrato com o fornecedor do sistema de protocolo com cláusulas de proteção de dados (Art. 46 LGPD)",
        "Plano de resposta a incidentes com notificação ao DPO em até 24h",
    ], ensure_ascii=False),
    "riscos_residuais": json.dumps([
        "Risco residual de acesso não autorizado por um colaborador interno mal-intencionado — mitigado por segregação de acessos e auditoria",
        "Risco residual de vazamento em caso de falha do sistema ou ação do fornecedor externo — mitigado por contrato e backups",
    ], ensure_ascii=False),
    "restricoes_publicacao": json.dumps([
        "O RIPD deste tratamento pode ser publicado integralmente, uma vez que não contém medidas de segurança críticas nem informações que possam comprometer a segurança da Organização.",
        "A versão publicizável (exportação com publico=1) é adequada para publicação em site e documentos de transparência."
    ], ensure_ascii=False),
    # Não aprovado ainda (rascunho) — aprovado_por e aprovado_em permanecem NULL
})

print()
print("=" * 60)
print("Pré-completo dos RIPDs de exemplo — OK")
print("=" * 60)

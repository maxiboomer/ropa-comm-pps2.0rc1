# 🚧 Produto em Construção: Next Steps para RoPA

> **Objetivo:** Definir as próximas evoluções priorizadas para o sistema RoPA, alinhado ao roadmap de implantação e às necessidades de conformidade LGPD/PPSI 2.0.

## 📊 Estado Atual (baseline)

| Indicador | Valor |
|-----------|-------|
| Atividades reguladas cadastradas | 5 |
| Completude média | 94,8% |
| RIPDs cadastrados | 2 (um aprovado, um em rascunho) |
| Usuários ativos (mock) | 3 |
| Tempo médio de criação de atividade | ~15 min |
| Incidentes críticos (30 dias) | 0 |
| Uptime (30 dias) | 100% |

> **Observação:** O Roadmap de Implantação (Fase 0–4) deve ser mantido como artefato de planejamento institucional. Este documento foca no backlog de evolução do produto.

---

## 🔭 Visão de Produto (24 meses)

> **De:** Sistema fragmentado de planilhas e documentos dispersos  
> **Para:** Sistema consolidado de Gestão de Registro de Operações de Tratamento (RoPA) que:  
> - Garanta conformidade LGPD Art. 37 e PPSI 2.0  
> - Permita auditoria e rastreabilidade completa  
> - Reduza tempo de preenchimento e atualização  
> - Integre-se ao ecossistema de TI da Organização  
> - Suporte múltiplas unidades/organizações no mesmo ambiente  

**Resultado esperado:** 95%+ de completude em todas as atividades cadastradas; RIPD sempre em dia; tempo de manutenção do registro reduzido em 50%+ vs. processo manual.

---

## 🧩 Roadmap de Evolução (6–12 meses)

### Fase 1 — Consolidação e Qualidade (próximos 2–3 meses)
*Meta: garantir que o produto atual é estável, completo e confiável para uso institucional.*

1. **Completude ≥ 95% em todas as atividades existentes**
   - Atividades #1, #2, #3, #5 necessitas de preenchimento adicionais
   - Campos críticos: tipos de dados sensíveis, operadores, compartilhamento, medidas de segurança
   - Responsável: Encarregado LGPD + Unidade de TI

2. **Material de onboarding para novos usuários**
   - Guia de preenchimento (bloco 4.1–4.6) com exemplos
   - Vídeo curto (5–10 min) demonstrando fluxo completo
   - Cheat sheet de hipóteses legais mais comuns

3. **Validação de RIPD em fluxo real**
   - Usar RIPD #1 (já aprovado) e RIPD #2 (em rascunho) como base
   - Validar se o formulário captura tudo que o controle 23.3 exige
   - Ajustar campos se necessário

4. **Correção do service file (warning semântico)**
   - `Environment=` no bloco `[Install]` é ignorado pelo systemd
   - Mover variáveis para `[Service]` ou usar `EnvironmentFile=`
   - Baixa urgência (não impacta runtime atual), mas polui logs de diagnóstico

---

### Fase 2 — Módulo ACL (quando recursos disponíveis)

> **Nota:** Módulo ACL pronto (`acl/`), mas **não integrado** ao `app.py`. Esta fase é a prioridade após consolidação.

**Pré-requisito:** Decisão do G1 (Formulário de elegibilidade + guarda de escopo) — ver rodada 1 da grilha.

1. **Integração do módulo ACL ao app.py**
   - Registrar seed de papéis via CLI (`flask acl-seed`)
   - Proteger rotas com `@require_permission`
   - Escopos: global (admin), unidade (DPO por unidade)

2. **Definição de papéis e atribuições**
   - `ADMIN_USUARIOS` — gerencia acesso (sem operar registros)
   - `DPO` — administra, aprova RIPDs, exporta (escopo: própria unidade ou global)
   - `OPERADOR` — cria/atualiza atividades (escopo: própria unidade)
   - `VISUALIZADOR` — leitura apenas
   - `APROVADOR_RIPD` — aprova/rejeita RIPDs (escopo: unidade da atividade)

3. **Dashboard de permissões (`/me/permissions`)**
   - Endpoint que retorna permissoes do usuário logado
   - Front-end usa isso para mostrar/ocultar botões

4. **Auditoria de atribuições**
   - Log de criação/remoção de atribuições (quem, quando, papel, escopo)
   - Endpoint para `ADMIN_USUARIOS` gerenciar

5. **Cache de permissões por request**
   - Evita múltiplas queries por request
   - Invalidação na mudança de atribuição

**Classificação:** `feature` (nova capacidade, não incremento)  
**Risco:** Medio (troca de modelo de acesso pode impactar usuários existentes)

---

### Fase 3 — Migração SQLite → PostgreSQL (quando critério atingido)

> **Critério de gatilho (decisão G1, adotada):** ≥500 atividades **OU** 10+ usuários simultâneos. Hoje: 5 atividades, 3 usuários (mock). Gatilho **não ativado**.

**Pré-requisito:** Alocação de recurso (TI + eventual orçamento de DB gerenciado)

1. **Provisionamento do PostgreSQL**
   - Escolha: DB gerenciado (cloud) ou self-hosted na VM
   - Configuração de acesso (usuário, senha, rede)

2. **Migração de schema e dados**
   - Usar `sqlite3 .dump` → importação no PostgreSQL, OU
   - Usar Flask-Migrate com migração de schema + script de ETL
   - Validar integridade dos dados (contagem, checksum de campos críticos)

3. **Atualização de configuração**
   - Variável `DATABASE_URL` com connection string PostgreSQL
   - Pool de conexões (SQLAlchemy ou raw psycopg2)
   - Testar em homologação antes de produção

4. **Rollback plan**
   - Mantener SQLite como fallback durante transição
   - Procedimento documentado de reversão

**Classificação:** `feature` (mudança infraestrutural significativa)  
**Risco:** Alto (migração de dados com potencial de perda; downtime durante transição)

---

### Fase 4 — Expansão (quando adotação estabilizada)

> **Entrada:** após consolidação (Fase 1) e estabilização do uso com pelo menos 3–5 unidades cadastrando atividades regularmente.

1. **Integração com sistema de protocolo/Protocolos**
   - Importar/atividade de protocolo já existente no sistema de TI
   - Evitar duplicidade de cadastro

2. **Exportação para SEI/processo**
   - Gerar PDF institucional já pronto para arquivamento
   - Link entre atividade e número de processo SEI

3. **Dashboard analítico**
   - Vista consolidada: completude por unidade, RIPDs aprovados/em revisão, tendência
   - Gráficos de cobertura de bases legais, tipos de dados mais comuns

4. **Alertas de vencimento de RIPD**
   - RIPD "desatualizado" quando a atividade vinculada muda
   - Notificação para DPO revisar

5. **Papel de auditores (visualização read-only ampliada)**
   - Auditor interno/externo com acesso a tudo, mas sem escrita
   - Exportação de log de auditoria para análise

6. **Múltiplas organizações/unidades (multi-tenant leve)**
   - Isolamento de dados por unidade organizacional
   - Cada unidade vê apenas suas atividades (com exceção de DPO global)

**Classificação:** mista — algumas são `feature` (dashboard, multi-tenant), outras são `increment` (exportação SEI, alertas)

---

## 🚦 Priorização (MoSCoW)

| Prioridade | Item | Fase | Observação |
|------------|------|------|------------|
| **MUST** | Completude ≥95% em atividades existentes | 1 | Objetivo de qualidade mínimo |
| **MUST** | Material de onboarding | 1 | Baixa complexidade, alto impacto |
| **MUST** | Validar formulário RIPD no fluxo real | 1 | Base para confiança no módulo |
| **MUST** | Módulo ACL integrado | 2 | Pronto, só falta integração |
| **SHOULD** | Correção do service file | 1 | Baixa urgência, mas limpeza recomendada |
| **SHOULD** | Dashboard analítico | 4 | Valia quando há múltiplas unidades |
| **SHOULD** | Alertas de RIPD desatualizado | 4 | Melhora governança |
| **COULD** | Exportação SEI/processo | 4 | Integração com ecossistema |
| **COULD** | Multi-tenant ( múltiplas organizações) | 4 | Depende de adoção |
| **WON'T** (agora) | LRTI de auditoria externa (fontes de risco no controle 21) | - | Não está no escopo do RoPA; módulo separado |
| **WON'T** (agora) | Migrar para PostgreSQL antes do gatilho | 3 | Critério não atingido; SQLite funciona |

---

## 📋 Back

- **Feedback dos envolvidos:** Coletar feedback de DPO, TI e administradores após 30 dias de uso estável
- **Revisão do roadmap:** Reavaliar priorizações a cada 2 meses ou quando houver mudança normativa relevante
- **Critério de sucesso Fase 1:** 100% das atividades com completude ≥80% (já atingido); ≥95% em todas as atividades existentes

---

## 🔗 Referências

- [ ] [PPSI 2.0 — Controle 19](https://www.gov.br/governodigital/pt-br/privacidade-e-seguranca/ppsi-2.0)
- [ ] [Guia para Elaboração do ROPA (PPSI 2.0, v1.0)]( link interno)
- [ ] [LGPD — Lei 13.709/2018, Art. 37]( link interno)
- [ ] [Roadmap de Implantação RoPA-WEB (DOCX)](./Roadmap_Implantacao_RoPA.docx) — artefato institucional de fase 0–4
- [ ] [Módulo ACL — README](./README_ACL.md)
- [ ] [Banco de dados — schema atual](https://ropa.netspin.com.br) (acesso via `python ropa.py ver <id>` ou `/listar` no app)

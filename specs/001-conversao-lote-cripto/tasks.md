# Tasks: Conversão em Lote e Criptomoedas com Fallback

**Input**: Design documents from `specs/001-conversao-lote-cripto/`

**Prerequisites**: [plan.md](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/specs/001-conversao-lote-cripto/plan.md), [spec.md](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/specs/001-conversao-lote-cripto/spec.md)

**Organization**: Tarefas agrupadas por User Story para possibilitar desenvolvimento e testes independentes de cada funcionalidade.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Inicialização e configuração de ambiente e ferramentas de execução.

- [ ] T001 Configurar ambiente de execução e `PYTHONPATH` nos arquivos `pytest.ini` e `.env`
- [ ] T002 [P] Configurar workspace e paths do Python em `.vscode/settings.json`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Estruturas de dados base e modelos compartilhados por todas as user stories.

- [ ] T003 [P] Criar modelos de dados `BatchItem`, `BatchResultItem`, `BatchReport` e `CryptoQuote` em `src/models.py`
- [ ] T004 Atualizar motor base de conversão de moedas com suporte a taxas e validação de divisão por zero em `src/conversor_moeda.py`
- [ ] T005 [P] Criar testes unitários do conversor base em `tests/test_conversor_moeda.py`

---

## Phase 3: User Story 1 - Processamento em Lote via Arquivo (Priority: P1) 🎯 MVP

**Goal**: Permitir envio de arquivos `.csv` e `.json` para conversão em lote com isolamento estrito de falhas por linha e geração de relatório consolidado.

**Independent Test**: Executar `pytest tests/test_batch_processor.py` e validar processamento de arquivo com linhas válidas e inválidas sem interrupção.

### Implementation for User Story 1

- [ ] T006 [P] [US1] Implementar leitores e validadores de arquivos CSV e JSON em `src/batch_processor.py`
- [ ] T007 [US1] Implementar motor de processamento iterativo com isolamento de falhas por linha em `src/batch_processor.py`
- [ ] T008 [P] [US1] Implementar gerador e exportador de relatório textual consolidado (com 8 casas para criptos) em `src/report_generator.py`
- [ ] T009 [P] [US1] Criar testes unitários para o processador de lote e relatórios em `tests/test_batch_processor.py`

---

## Phase 4: User Story 2 - Suporte a Criptomoedas com Fallback (Priority: P2)

**Goal**: Consulta dinâmica de cotações em tempo real com tolerância a falhas via fallback entre APIs primária e secundária.

**Independent Test**: Executar `pytest tests/test_crypto_service.py` e simular queda da API primária (HTTP 500/timeout), verificando resposta correta via secundária.

### Implementation for User Story 2

- [ ] T010 [P] [US2] Implementar cliente de API primária com timeout configurável em `src/crypto_service.py`
- [ ] T011 [P] [US2] Implementar cliente de API secundária como fonte de contingência em `src/crypto_service.py`
- [ ] T012 [US2] Implementar gerenciador de fallback com tratamento de erros de conexão, timeouts e status HTTP em `src/crypto_service.py`
- [ ] T013 [US2] Integrar `CryptoService` ao fluxo de `obter_taxa_conversao` em `src/conversor_moeda.py`
- [ ] T014 [P] [US2] Criar testes unitários para resiliência e fallback de criptomoedas em `tests/test_crypto_service.py`

---

## Phase 5: Integração CLI & Polish (Cross-Cutting Concerns)

**Purpose**: Interface do usuário, testes de integração de ponta a ponta e validação global.

- [ ] T015 Atualizar menu principal e fluxo interativo de lote/cripto em `src/main.py`
- [ ] T016 Criar ponto de entrada raiz em `main.py`
- [ ] T017 [P] Criar testes unitários da interface CLI em `tests/test_main.py`
- [ ] T018 [P] Criar testes de aceitação ponta a ponta para os Critérios 1, 2 e 3 em `tests/test_acceptance.py`
- [ ] T019 Executar suíte completa do `pytest` e validar conformidade com as regras do `AGENTS.md`

---

## Dependencies & Execution Order

```text
Phase 1: Setup (T001, T002)
   ↓
Phase 2: Foundational (T003, T004, T005)
   ↓
Phase 3: User Story 1 (T006 → T007 → T008, T009) ───┐
   ↓                                                ├─→ Phase 5: CLI & Polish (T015-T019)
Phase 4: User Story 2 (T010, T011 → T012 → T013, T014)┘
```

### Parallel Opportunities

- `T001` e `T002` podem rodar em paralelo.
- `T003` e `T005` podem rodar em paralelo.
- `T006`, `T008` e `T009` podem rodar em paralelo após `T003`.
- `T010`, `T011` e `T014` podem rodar em paralelo.
- `T017` e `T018` podem rodar em paralelo após `T015`.

---

## Implementation Strategy

### MVP First (User Story 1)
1. Concluir Setup (Fase 1) e Fundação (Fase 2).
2. Implementar User Story 1 (Fase 3: processamento em lote).
3. Validar de forma independente com `tests/test_batch_processor.py`.

### Entrega Incremental
1. Adicionar User Story 2 (Fase 4: criptomoedas e fallback).
2. Validar com `tests/test_crypto_service.py`.
3. Integrar na CLI e validar aceitação completa (Fase 5).

# Feature Specification: Conversão em Lote e Criptomoedas com Fallback

**Feature Branch**: `001-conversao-lote-cripto`

**Created**: 2026-09-04

**Status**: Ready

**Input**: User description: "Conversão em lote via arquivos CSV/JSON e suporte a criptomoedas com fallback de cotação resiliente"

---

## User Scenarios & Testing

### User Story 1 - Processamento em Lote via Arquivo (Priority: P1) 🎯 MVP

Como usuário do sistema, quero processar conversões monetárias em lote enviando arquivos CSV ou JSON para obter um relatório consolidado com os resultados calculados e mensagens de erro específicas por linha, sem que falhas pontuais interrompam o processamento global.

**Why this priority**: Permite que os usuários automatizem a conversão de dezenas ou centenas de registros de forma simultânea e confiável, entregando alto valor operacional imediato.

**Independent Test**: Pode ser validado submetendo um arquivo CSV com registros válidos e inválidos e verificando o relatório final gerado sem interrupção da execução.

**Acceptance Scenarios**:

1. **Given** o usuário envia um arquivo CSV válido contendo múltiplos pares de moedas e valores, **When** o sistema processa a solicitação de lote, **Then** ele calcula todas as conversões e retorna um relatório consolidado de sucesso.
2. **Given** o arquivo submetido contém ao menos uma linha com dados corrompidos ou moeda inválida, **When** o processamento em lote é executado, **Then** o sistema registra o erro apenas na linha incorreta e processa as demais normalmente.

---

### User Story 2 - Conversão de Criptomoedas com Alta Disponibilidade (Priority: P2)

Como usuário do sistema, quero consultar cotações e converter valores em criptomoedas de forma confiável, garantindo que o sistema alterne automaticamente para uma API secundária caso o serviço primário fique instável ou indisponível.

**Why this priority**: Agrega suporte a ativos digitais voláteis garantindo tolerância a falhas externas em tempo real.

**Independent Test**: Pode ser validado simulando erro 500 ou timeout na API primária e verificando que a cotação é concluída através da API secundária.

**Acceptance Scenarios**:

1. **Given** a API primária de cotação de criptomoedas está indisponível, **When** o usuário solicita a conversão de uma criptomoeda, **Then** o sistema ativa o mecanismo de fallback acionando a API secundária e retorna o valor correto.

---

## Edge Cases

- Arquivos CSV com linhas vazias ou cabeçalhos ausentes.
- Arquivos JSON malformatados sintaticamente.
- Valores numéricos negativos ou não conversíveis em float.
- Moedas não cadastradas ou inexistentes.
- Queda simultânea de ambas as APIs de criptomoeda.
- Divisão por zero no cálculo de taxas.

---

## Requirements

### Functional Requirements

- **FR-001**: O sistema DEVE prover interface para upload e leitura de arquivos nos formatos `.csv` e `.json`.
- **FR-002**: O motor DEVE validar se a estrutura do arquivo contém os campos obrigatórios (`moeda_origem`, `moeda_destino`, `valor`).
- **FR-003**: O sistema DEVE processar cada linha iterativamente com isolamento estrito de falhas por registro.
- **FR-004**: O sistema DEVE gerar e exportar relatório textual consolidado com estatísticas de lote e detalhamento por linha (8 casas para criptomoedas).
- **FR-005**: O sistema DEVE integrar ao menos uma API primária de cotação de criptomoedas com timeout configurável.
- **FR-006**: O sistema DEVE detectar erros de rede, timeouts e HTTP 429/500/503 e executar fallback para a API secundária.
- **FR-007**: O sistema DEVE lançar `ValueError` em caso de divisão por zero ou moedas não suportadas conforme o `AGENTS.md`.

---

## Success Criteria

- **SC-001**: 100% dos testes unitários e de integração passam via `pytest`.
- **SC-002**: O processamento de um lote com registros corrompidos não interrompe as demais linhas válidas.
- **SC-003**: O chaveamento entre API primária e secundária ocorre em menos de 3.5 segundos.

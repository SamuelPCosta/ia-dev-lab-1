# Proposal: Conversão em Lote e Suporte a Criptomoedas com Fallback

## Objetivo Geral

Expandir as capacidades do Conversor CLI para permitir o processamento automatizado de conversões monetárias em lote através de arquivos estruturados (`.csv` e `.json`) e integrar o suporte a criptomoedas (como Bitcoin) com arquitetura resiliente de fallback automático entre APIs de mercado.

## User Stories

1. **User Story 1 - Processamento em Lote via Arquivo:**
   > *Como usuário do sistema, quero processar conversões monetárias em lote enviando arquivos CSV ou JSON para obter um relatório consolidado com os resultados calculados e mensagens de erro específicas por linha, sem que falhas pontuais interrompam o processamento global.*

2. **User Story 2 - Conversão de Criptomoedas com Alta Disponibilidade:**
   > *Como usuário do sistema, quero consultar cotações e converter valores em criptomoedas de forma confiável, garantindo que o sistema alterne automaticamente para uma API secundária caso o serviço primário fique instável ou indisponível.*

## Why

Atualmente, o conversor suporta apenas entradas manuais e individuais de moedas fiduciárias estáticas (real, dólar e euro) pelo terminal. Para atender fluxos operacionais que exigem conversão de múltiplos registros simultâneos e cotações dinâmicas de ativos digitais (criptomoedas), é necessário automatizar o processamento em lote com isolamento de falhas e garantir alta disponibilidade nas consultas de cotação externa através de mecanismos de resiliência.

## What Changes

- **Processamento em Lote:** Criação de módulo para ler, validar e processar arquivos `.csv` e `.json` com pares de moedas e valores.
- **Isolamento de Falhas e Relatórios:** Mecanismo de tratamento de exceções por linha e exportação de relatório textual consolidado com status de cada registro.
- **Suporte a Criptomoedas com Fallback:** Integração de API primária e secundária de cotação em tempo real com detecção de falhas de rede, timeouts e erros HTTP (429, 500, 503) e chaveamento automático.
- **Interface CLI Aprimorada:** Atualização do menu principal para suportar seleção de modo em lote e conversão de criptomoedas.

## Capabilities

### New Capabilities
- `batch-conversion`: Suporte a leitura, validação e execução em lote de conversões a partir de arquivos CSV e JSON com geração de relatórios consolidados.
- `crypto-fallback`: Consulta de cotações de criptomoedas em tempo real com tolerância a falhas via fallback entre APIs primária e secundária.

### Modified Capabilities
- `currency-conversion`: Extensão da base de cotações para integrar ativos digitais com as taxas fiduciárias existentes.

## Impact

- **Código Fonte (`src/`):** Adição de `src/batch_processor.py`, `src/crypto_service.py`, `src/models.py`, `src/report_generator.py` e atualização de `src/conversor_moeda.py` e `src/main.py`.
- **Testes (`tests/`):** Criação de testes unitários e testes de integração com sufixos alfabéticos (`test_batch_processor.py`, `test_crypto_service.py`, `test_acceptance.py`).
- **Dependências:** Uso da biblioteca padrão do Python (`urllib.request`, `json`, `csv`), mantendo compatibilidade total sem dependências externas não registradas.

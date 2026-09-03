# Tasks: Conversão em Lote e Suporte a Criptomoedas com Fallback

## 1. Estrutura de Dados e Tipagens Base

- [x] 1.1 Criar modelos de dados e dataclasses em `src/models.py` para representar itens de entrada de lote (`BatchItem`), resultados de processamento (`BatchResultItem`, `BatchReport`) e cotação de criptomoedas.
- [x] 1.2 Atualizar `src/conversor_moeda.py` para unificar o fluxo de conversão com suporte a taxas estáticas e dinâmicas (criptomoedas), garantindo tratamento de divisão por zero com `ValueError`.

## 2. Módulo de Processamento em Lote (Módulo 1)

- [x] 3.1 Implementar leitores e validadores de arquivos CSV e JSON em `src/batch_processor.py`, validando campos obrigatórios (`moeda_origem`, `moeda_destino`, `valor`) e tipos.
- [x] 3.2 Implementar motor de processamento em lote iterativo em `src/batch_processor.py`, garantindo isolamento de falhas por linha para que registros inválidos não interrompam a execução do restante do lote.
- [x] 3.3 Implementar gerador e exportador de relatório consolidado em formato de texto (`src/batch_processor.py` / `src/report_generator.py`) com resumo de sucessos, falhas detalhadas por linha e estatísticas do lote.
- [x] 3.4 Criar testes unitários em `tests/test_batch_processor.py` (com sufixos alfabéticos) cobrindo lote 100% válido (Critério 1), lote com linhas corrompidas/moedas inválidas (Critério 2) e arquivos malformatados.

## 3. Módulo de Criptomoedas e Resiliência com Fallback (Módulo 2)

- [x] 2.1 Implementar cliente de API primária em `src/crypto_service.py` para consulta de cotações de criptomoedas (ex: Bitcoin/BRL e Bitcoin/USD) via requisição HTTP resiliente com timeout configurável.
- [x] 2.2 Implementar cliente de API secundária em `src/crypto_service.py` como fonte alternativa de cotação.
- [x] 2.3 Implementar lógica do gerenciador de fallback em `src/crypto_service.py` que detecta timeouts, falhas de conexão e códigos HTTP de erro (429, 500, 503) na API primária e aciona a secundária automaticamente.
- [x] 2.4 Criar testes unitários em `tests/test_crypto_service.py` (com sufixos alfabéticos) cobrindo sucesso na primária, fallback em caso de erro 500/timeout/429 na primária (Critério 3) e erro quando ambas as APIs falharem.

## 4. Integração na CLI (`main.py`)

- [x] 4.1 Atualizar menu principal em `src/main.py` adicionando opções para: (1) Conversão individual (moedas e cripto), (2) Processamento em lote via arquivo (.csv / .json).
- [x] 4.2 Implementar fluxo interativo de upload/especificação de caminho de arquivo de lote na CLI e exibição/gravação do relatório consolidado.
- [x] 4.3 Criar testes unitários da interface CLI em `tests/test_main.py` com sufixos alfabéticos.

## 5. Validação de Aceite e Testes End-to-End

- [x] 5.1 Criar suite de testes de integração em `tests/test_acceptance.py` validando os Critérios de Aceite 1, 2 e 3 de ponta a ponta.
- [x] 5.2 Executar suíte completa do `pytest` e validar conformidade com as regras do `AGENTS.md` (type hints, docstrings Google, ausência de comentários internos, regras de nomenclatura de testes).


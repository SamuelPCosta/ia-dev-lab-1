# Especificação de Requisitos, PRD e Critérios de Aceite

Documento de especificação contendo as User Stories, o Product Requirements Document (PRD) e os Critérios de Aceite em formato BDD (Given / When / Then) para o sistema de conversão de moedas.

---

## 1. User Stories

### User Story 1 – Processamento em Lote via Arquivo
> **Como** usuário do sistema,  
> **quero** processar conversões monetárias em lote enviando arquivos CSV ou JSON,  
> **para** obter um relatório consolidado com os resultados calculados e mensagens de erro específicas por linha, sem que falhas pontuais interrompam o processamento global.

### User Story 2 – Conversão de Criptomoedas com Alta Disponibilidade
> **Como** usuário do sistema,  
> **quero** consultar cotações e converter valores em criptomoedas de forma confiável,  
> **para** garantir que o sistema alterne automaticamente para uma API secundária caso o serviço primário fique instável ou indisponível.

---

## 2. Product Requirements Document (PRD)

### Módulo 1: Conversão em Lote via Arquivo
- **REQ-01 (Interface de Entrada):** O sistema deve prover uma interface ou endpoint para o upload/leitura de arquivos nos formatos `.csv` e `.json`.
- **REQ-02 (Validação de Estrutura):** O motor de processamento deve validar se a estrutura do arquivo contém os campos obrigatórios (`moeda_origem` e `moeda_destino`, além de `valor`).
- **REQ-03 (Processamento Iterativo):** O sistema deve processar cada linha do arquivo iterativamente utilizando a base de cotações existente.
- **REQ-04 (Isolamento de Falhas):** O sistema deve isolar falhas de linhas individuais, garantindo que um erro em um registro (dados corrompidos, moeda não encontrada, divisão por zero) não interrompa o processamento do restante do lote.
- **REQ-05 (Relatório Consolidado):** O sistema deve gerar e exportar um relatório final consolidado (em formato de texto) indicando o status de sucesso ou a mensagem de erro específica de cada linha.

### Módulo 2: Suporte a Criptomoedas com Fallback
- **REQ-06 (Integração Primária):** O sistema deve integrar ao menos uma API primária de mercado para consulta de cotações de criptomoedas (ex: Bitcoin).
- **REQ-07 (Detecção de Falhas):** O sistema deve detectar falhas de conexão, timeouts ou códigos de erro HTTP (ex: 500, 503, 429) na API primária.
- **REQ-08 (Fallback Automático):** O sistema deve implementar uma lógica de fallback que, mediante falha da API primária, aciona automaticamente uma API secundária de cotação de criptos.

---

## 3. Critérios de Aceite (Given / When / Then)

### Critério 1: Conversão em lote bem-sucedida
* **Given:** O usuário envia um arquivo CSV válido contendo múltiplos pares de moedas e valores.
* **When:** O sistema processa a solicitação de lote.
* **Then:** Ele calcula todas as conversões e retorna um relatório consolidado de sucesso.

### Critério 2: Tratamento de linha inválida no lote
* **Given:** O arquivo submetido contém ao menos uma linha com dados corrompidos ou moeda inválida.
* **When:** O processamento em lote é executado.
* **Then:** O sistema registra o erro apenas na linha incorreta e processa as demais normalmente.

### Critério 3: Suporte a criptomoeda com fallback automático
* **Given:** A API primária de cotação de criptomoedas está indisponível.
* **When:** O usuário solicita a conversão de uma criptomoeda.
* **Then:** O sistema ativa o mecanismo de fallback acionando a API secundária e retorna o valor correto.

---

## 4. Matriz de Rastreabilidade

| Requisito / Critério | Componente no Código (`src/`) | Testes Automatizados (`tests/`) |
|---|---|---|
| **User Story 1 / REQ-01 a REQ-05 / Critérios 1 e 2** | [`src/batch_processor.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/src/batch_processor.py)<br>[`src/report_generator.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/src/report_generator.py) | [`tests/test_batch_processor.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/tests/test_batch_processor.py)<br>[`tests/test_acceptance.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/tests/test_acceptance.py#L16-L64) |
| **User Story 2 / REQ-06 a REQ-08 / Critério 3** | [`src/crypto_service.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/src/crypto_service.py)<br>[`src/conversor_moeda.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/src/conversor_moeda.py) | [`tests/test_crypto_service.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/tests/test_crypto_service.py)<br>[`tests/test_acceptance.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/tests/test_acceptance.py#L66-L115) |
| **Interface CLI** | [`src/main.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/src/main.py)<br>[`main.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/main.py) | [`tests/test_main.py`](file:///g:/Mestrado/Engenharia%20de%20Software%20II/ia-dev-lab/tests/test_main.py) |

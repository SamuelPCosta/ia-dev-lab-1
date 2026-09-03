# Design Document: Conversão em Lote e Criptomoedas com Fallback

## 1. Product Requirements Document (PRD)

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
- **REQ-09 (Transparência de Sucesso):** O sistema deve retornar a conversão da criptomoeda com sucesso para o usuário, independentemente de qual das duas APIs respondeu, desde que ao menos uma esteja ativa.

---

## 2. Critérios de Aceite (Given / When / Then)

### Critério 1: Conversão em lote bem-sucedida
- **Given:** o usuário envia um arquivo CSV válido contendo múltiplos pares de moedas e valores.
- **When:** o sistema processa a solicitação de lote.
- **Then:** ele calcula todas as conversões e retorna um relatório consolidado de sucesso.

### Critério 2: Tratamento de linha inválida no lote
- **Given:** o arquivo submetido contém ao menos uma linha com dados corrompidos ou moeda inválida.
- **When:** o processamento em lote é executado.
- **Then:** o sistema registra o erro apenas na linha incorreta e processa as demais normalmente.

### Critério 3: Suporte a criptomoeda com fallback automático
- **Given:** a API primária de cotação de criptomoedas está indisponível.
- **When:** o usuário solicita a conversão de uma criptomoeda.
- **Then:** o sistema ativa o mecanismo de fallback acionando a API secundária e retorna o valor correto.

---

## 3. Arquitetura e Decisões Técnicas

### 3.1 Camada de Dados e Modelos (`src/models.py`)
- `BatchItem`: Estrutura com `linha: int`, `moeda_origem: str`, `moeda_destino: str`, `valor: float`.
- `BatchResultItem`: Representa o resultado de cada linha contendo `linha: int`, `status: str` ("SUCESSO" | "ERRO"), `resultado: float | None`, `mensagem_erro: str | None`.
- `BatchReport`: Agregação com estatísticas (`total_linhas`, `total_sucesso`, `total_falhas`, `itens: list[BatchResultItem]`).

### 3.2 Processador em Lote (`src/batch_processor.py`)
- Leitores dedicados para CSV (`csv.DictReader`) e JSON (`json.load`).
- Iterador com bloco `try/except` por registro, encapsulando exceções de validação (`ValueError`), taxas indisponíveis e divisões por zero sem interromper o laço.

### 3.3 Provedores e Resiliência de Criptomoedas (`src/crypto_service.py`)
- **Provedor Primário:** Consulta API externa via `urllib.request.urlopen` com timeout definido (ex: 3.0 segundos).
- **Provedor Secundário:** Consulta API alternativa (ex: AwesomeAPI / Binance / Coinbase).
- **Gerenciador de Fallback:** Captura `urllib.error.HTTPError`, `urllib.error.URLError`, `TimeoutError` e status HTTP `>= 400`. Ao detectar falha, delega imediatamente para o provedor secundário. Caso ambos falhem, lança `ValueError` com mensagem explicativa.

### 3.4 Decisões de Design
- **Biblioteca Padrão vs Externa:** Utilização de `urllib.request`, `json` e `csv` da biblioteca padrão do Python para garantir leveza e conformidade com `requirements.txt`.
- **Tratamento de Exceções:** Lançamento explícito de `ValueError` para divisões por zero ou moedas não suportadas, respeitando o padrão definido no `AGENTS.md`.

---

## 4. Riscos e Mitigações

| Risco | Impacto | Mitigação |
|---|---|---|
| Timeout ou lentidão excessiva em chamadas HTTP externas | Degradação da experiência na CLI | Configuração estrita de timeout (ex: 3s) e fallback imediato |
| Rate limiting (HTTP 429) em APIs públicas gratuitas | Indisponibilidade temporária do serviço | Alternância automática para a API secundária com endpoints distintos |
| Arquivos CSV/JSON com formatos heterogêneos | Falha de parsing | Validação defensiva de chaves/cabeçalhos com mensagens de erro claras por linha |

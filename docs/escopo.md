# Escopo do Projeto: Conversor de Moedas

## 1. Funcionalidades Escolhidas
1. **Conversão em Lote via Arquivo:** Permitir o envio de um arquivo estruturado (CSV/JSON) contendo múltiplos pedidos de conversão, processando-os em lote e gerando um relatório consolidado de saída.
2. **Suporte a Criptomoedas com Fallback de Cotação:** Integrar ativos digitais ao conversor, implementando um mecanismo robusto que alterna automaticamente para uma API secundária caso o serviço principal falhe ou fique indisponível.

## 2. Justificativa para SDD
Essas funcionalidades são boas candidatas para Spec-Driven Development porque envolvem regras de negócio complexas, fluxos assíncronos e tratamento rigoroso de exceções. Elas apresentam diversos casos de borda (como falhas de rede em cascata, rate limits e arquivos corrompidos) e modificam múltiplas camadas do sistema. Uma especificação detalhada previne ambiguidades e garante que a IA implemente os critérios de aceite e validações corretamente.
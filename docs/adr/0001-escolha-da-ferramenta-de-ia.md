# 1. Escolha da Ferramenta de IA para Desenvolvimento

* Status: Aceito
* Data: 2026-08-27

## Contexto

Para o desenvolvimento do projeto ia-dev-lab, fez-se necessária a escolha de um ambiente assistido por IA que permitisse geração de código, suporte a arquivos de instrução de contexto (como AGENTS.md) e automação via linha de comando/IDE.

## Decisão

Optou-se pela combinação do VS Code como ambiente integrado de desenvolvimento (IDE) em conjunto com a extensão CodeX / GitHub Copilot para assistência local de código.

## Consequências

### Positivas
- Integração nativa com a IDE, permitindo autocompletar e geração de trechos em tempo real.
- Suporte à leitura de regras de escopo e contexto do repositório.
- Redução do tempo necessário para criar suítes de testes unitários.

### Negativas
- Dependência de conexão com a internet para requisições de modelos maiores.
- Necessidade de revisão humana contínua nos prompts para evitar divergências nas convenções do projeto.
- Custo computacional elevado e limite de tokens dependendo da cota da API.
- Possibilidade de alucinação no código ao sugerir métodos ou bibliotecas inexistentes.
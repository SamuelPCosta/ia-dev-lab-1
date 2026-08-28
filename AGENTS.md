# AGENTS.md
## Sobre o projeto
Projeto simples em Python para conversão de unidades de medida e moedas. O projeto busca ser leve, modular e fácil de testar via linha de comando.

## Comandos
- `python main.py` -> Executa a aplicação CLI
- `pytest` -> Roda a suíte de testes unitários

## Convenções de código
- Utilize type hints em todas as funções
- Documente funções usando docstrings no formato Google
- Siga o zen de pyhton
- O Codigo é criado dentro da pasta src
- Os testes são criados na pasta tests

## Regras customizadas por escopo
### Pasta `tests/`
- Todo teste criado nesta pasta deve ter uma letra (ordem alfabética) ao final do nome.
### Pasta `src/`
- Trate divisões por zero lançando a exceção `ValueError`.

## Não fazer
- Não utilize bibliotecas externas fora do `requirements.txt`
- Nunca adicione comentários dentro do corpo do código
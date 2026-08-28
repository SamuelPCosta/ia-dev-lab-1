# Comparação entre prompts da etapa 4

## Prompt fraco 
- oi, faz o main simples q usa a func converter_moeda.

## Prompt eficaz
- Crie o arquivo main.py para ser o ponto de entrada da aplicação. O script deve importar as funções do módulo src/conversor\_moeda.py, exibir um menu interativo no terminal onde o usuário pode escolher qual moeda converter, receber os valores digitados pelo usuário, chamar a função correspondente e exibir o resultado formatado. Como exemplo de fluxo, o programa deve pedir o valor em BRL e a moeda desejada, chamando converter\_moeda(valor, taxa) e mostrando o resultado final. Siga estritamente as regras do AGENTS.m. Para validar, o script deve rodar sem erros via terminal com o comando python src/main.py
# Explicação do Sistema Bancário

Fiz essa solução pensando no problema do banco digital de uma forma simples, mas já pensando em como ela funcionaria de verdade em um ambiente real.

## O que o sistema faz

Ele registra entradas e saídas de dinheiro nas contas dos clientes e permite consultar o saldo de qualquer cliente, tanto o saldo atual quanto o saldo em um momento do passado.

Tudo roda pelo terminal sem frontend, somente para mostrar como funciona a arquitetura.

## Como organizei a arquitetura

Separei o código em duas partes principais:

1. **main.py**  
   É só a interface com o usuário (o menu do terminal).  
   Ele pergunta o que a pessoa quer fazer e chama o sistema. Não tem regra de negócio aqui.

2. **sistema.py**  
   Aqui está toda a lógica. Tem três classes:

   - `Movimentacao`: representa uma entrada ou saída de dinheiro (com valor, descrição e data/hora).
   - `Conta`: representa a conta de um cliente. Ela guarda a lista de movimentações e o saldo atual.
   - `SistemaBancario`: é o "gerente" do sistema. Ele cuida de criar contas, registrar movimentações e consultar saldos. Também salva e carrega os dados.

### Por que separei assim?

Porque a regra de negócio (como calcular o saldo, como registrar uma movimentação) fica isolada da forma como o usuário interage e de como os dados são salvos.  
Se amanhã a gente quiser colocar uma API no lugar do menu do terminal, ou trocar o arquivo JSON por um banco de dados de verdade, a gente muda pouco código.

## Decisões importantes que tomei

### 1. O saldo é calculado a partir das movimentações
O saldo não é só um número solto. Ele é a soma de todas as movimentações.  
**Por quê?** Porque em sistema financeiro a gente precisa ter certeza de que o saldo sempre bate com o histórico. Se alguém perguntar “qual era o saldo no dia 10?”, o sistema soma só as movimentações até aquele dia.

### 2. Guardo o saldo atual separado
Além de calcular quando precisa, eu mantenho um campo `saldo_atual` atualizado.  
**Por quê?** Para a consulta de saldo atual ser rápida (não precisa somar tudo toda hora). Quando registro uma movimentação, eu atualizo os dois juntos.

### 3. Uso arquivo JSON só para demonstração
Como o banco de dados é teórico, eu salvei os dados em um arquivo JSON.  
**Por quê?** Assim qualquer pessoa consegue rodar o programa sem instalar banco de dados.  
Em produção eu usaria um banco relacional (como PostgreSQL) com transação, para garantir que ou a movimentação é salva completa ou não é salva nada.

### 4. Uma aplicação só
Não separei em vários serviços.  
**Por quê?** O problema ainda não é grande o suficiente para justificar a complexidade de microserviços. Uma aplicação bem organizada já resolve e é mais fácil de manter.

## Consistência e confiabilidade

- Toda vez que registro uma movimentação, o saldo é atualizado na mesma operação.
- Em um banco real isso seria feito dentro de uma transação do banco de dados (tudo ou nada).
- Se o arquivo não conseguir salvar, o programa avisa, mas não perde o que já estava na memória.
- Em produção a gente abortaria a operação se não conseguisse salvar.

## Como rodar no Windows

- Rode o seguinte arquivo
```cmd
python main.py
```

**Se aparecer erro "python não é reconhecido":**

- Instale o Python em: https://www.python.org/downloads/
- Durante a instalação, marque a opção **"Add Python to PATH"**.
- Feche e abra o Prompt de Comando novamente e tente de novo.

O programa cria sozinho o arquivo `dados_bancarios.json` na mesma pasta quando você começa a usar.

## O que eu documentaria para o time

- Que o saldo sempre deve ser igual à soma das movimentações.
- Que a persistência atual é só para demonstração.
- Onde trocar o código se formos colocar um banco de dados de verdade.
- Que a classe `Conta` é o lugar certo para colocar novas regras de negócio.

Essa foi a forma que achei mais clara de resolver o problema, pensando tanto na demonstração quanto em como evoluiria para um sistema real de banco.

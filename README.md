# Explicação do Sistema Bancário

Fiz essa solução pensando no problema do banco digital de uma forma simples, mas já pensando em como ela funcionaria de verdade em um ambiente real.

## O que o sistema faz

Ele registra depósitos e pagamentos nas contas dos clientes e permite consultar o saldo atual, o saldo em uma data do passado e o extrato completo.

Tudo roda pelo terminal (sem frontend), só para mostrar a arquitetura.

## Como organizei a arquitetura

Separei o código em duas partes:

1. **main.py** — só o menu do terminal. Não tem regra de negócio.
2. **sistema.py** — toda a lógica, com as classes:
   - `Movimentacao`: uma entrada ou saída (guarda o valor, a descrição, a data e o saldo logo depois dela).
   - `Conta`: a conta do cliente (lista de movimentações + saldo atual).
   - `SistemaBancario`: o gerente. Cuida das contas, usa uma trava para operações ao mesmo tempo e grava os dados com segurança.

### Por que separei assim?

Porque a regra de negócio fica isolada. Se amanhã quiser colocar uma API no lugar do menu ou trocar o arquivo por um banco de dados de verdade, muda pouco código.

## Decisões importantes

### 1. Dinheiro em centavos (inteiro)
Em vez de `float`, uso inteiro em centavos (R$ 1,50 = 150).  
**Por quê?** Float perde precisão nas contas. Com inteiro o saldo nunca “some” centavo.

### 2. Saldo nunca fica negativo
Antes de debitar, o sistema verifica se o saldo é suficiente.  
**Por quê?** Em banco real não se permite saldo negativo sem autorização especial.

### 3. Cada movimentação guarda o saldo logo depois dela
Não preciso somar tudo de novo para saber o saldo no passado.  
**Por quê?** Consulta histórica fica rápida e segura.

### 4. Trava simples (lock) para operações ao mesmo tempo
Quando duas operações tentam mexer na mesma conta ao mesmo tempo, uma espera a outra.  
**Por quê?** Evita que o saldo “fure” (duas pessoas pagando ao mesmo tempo e o saldo ficando negativo).

### 5. Pedido repetido não cobra duas vezes (idempotência)
Cada pedido pode ter um ID. Se o mesmo ID chegar de novo, o sistema ignora.  
**Por quê?** Em sistemas reais o cliente pode clicar duas vezes ou a rede pode reenviar o pedido.

### 6. Gravação segura
O sistema grava primeiro em um arquivo temporário e só depois substitui o arquivo oficial.  
**Por quê?** Se o computador desligar no meio da gravação, o arquivo não corrompe. Se não conseguir gravar, desfaz a operação na memória.

### 7. Uma aplicação só
Não separei em microserviços.  
**Por quê?** O problema ainda não justifica a complexidade. Uma aplicação bem organizada é mais fácil de manter e entender.

## Consistência e confiabilidade

- Toda operação de depósito ou pagamento atualiza o saldo e grava na mesma “transação”.
- Se a gravação falhar, a alteração é desfeita.
- Em produção isso seria uma transação de banco de dados (PostgreSQL, por exemplo).

## Como rodar no Windows

```cmd
python main.py
```

Se aparecer “python não é reconhecido”, instale o Python em https://www.python.org/downloads/ e marque **Add Python to PATH**.

O programa cria sozinho o arquivo `dados_bancarios.json`.

## Opção 8 – Demonstração automática

Faz uma demonstração ao professor, em poucos segundos:
- Um pedido repetido que não cobra duas vezes.
- 100 pagamentos ao mesmo tempo sem o saldo ficar negativo.

Essa foi a forma que achei mais clara e segura de resolver o problema, pensando tanto na demonstração quanto em como o sistema evoluiria para um ambiente real de banco.

"""
Interface de console para o Sistema Bancário Digital.

Simula as operações de registro de movimentações e consulta de saldo.
Execute com: python main.py
"""

import datetime
from sistema import SistemaBancario


def exibir_menu() -> None:
    print("\n" + "=" * 55)
    print("       SISTEMA BANCÁRIO DIGITAL")
    print("=" * 55)
    print("1. Criar nova conta")
    print("2. Registrar movimentação (crédito ou débito)")
    print("3. Consultar saldo atual")
    print("4. Consultar saldo em uma data/hora específica")
    print("5. Listar todas as contas")
    print("0. Sair")
    print("-" * 55)


def ler_texto_obrigatorio(mensagem: str) -> str:
    """Lê um texto que não pode ficar vazio."""
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Este campo é obrigatório. Tente novamente.")


def ler_valor_movimentacao() -> float:
    """Lê o valor da movimentação com validação."""
    while True:
        texto = input(
            "Valor da movimentação\n"
            "  → Use número positivo para crédito (ex: 150.50)\n"
            "  → Use número negativo para débito   (ex: -80.00)\n"
            "Valor: "
        ).strip()

        if not texto:
            print("O valor não pode ficar vazio.")
            continue

        try:
            valor = float(texto.replace(",", "."))  # aceita vírgula ou ponto
            if valor == 0:
                print("O valor não pode ser zero.")
                continue
            return valor
        except ValueError:
            print("Valor inválido. Digite apenas números (exemplo: 250.00 ou -75.50).")


def ler_data_hora() -> datetime.datetime:
    """Lê uma data e hora no formato AAAA-MM-DD HH:MM."""
    while True:
        texto = input(
            "Informe a data e hora (formato: AAAA-MM-DD HH:MM)\n"
            "Exemplo: 2026-11-29 14:30\n"
            "Data/hora: "
        ).strip()

        try:
            return datetime.datetime.strptime(texto, "%Y-%m-%d %H:%M")
        except ValueError:
            print("Formato inválido. Use exatamente: AAAA-MM-DD HH:MM")


def main() -> None:
    sistema = SistemaBancario()
    print("Sistema iniciado. Dados carregados (se existirem).")

    while True:
        exibir_menu()
        opcao = input("Escolha uma opção (0 a 5): ").strip()

        try:
            if opcao == "1":
                print("\n--- Criar Nova Conta ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente (ex: 001 ou joao123): ")
                nome = ler_texto_obrigatorio("Nome completo do cliente: ")
                sistema.criar_conta(id_cliente, nome)
                print(f"\nConta criada com sucesso!")
                print(f"Cliente: {nome} | ID: {id_cliente}")

            elif opcao == "2":
                print("\n--- Registrar Movimentação ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                valor = ler_valor_movimentacao()
                descricao = ler_texto_obrigatorio("Descrição da movimentação (ex: Salário, Transferência, Compra): ")

                movimentacao = sistema.registrar_movimentacao(id_cliente, valor, descricao)
                tipo = "Crédito" if valor > 0 else "Débito"
                print(f"\n{tipo} de R$ {abs(valor):.2f} registrado com sucesso!")
                print(f"Descrição: {descricao}")
                print(f"Data/hora: {movimentacao.data_hora.strftime('%d/%m/%Y %H:%M:%S')}")

            elif opcao == "3":
                print("\n--- Consultar Saldo Atual ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                saldo = sistema.consultar_saldo(id_cliente)
                print(f"\nSaldo atual do cliente {id_cliente}: R$ {saldo:.2f}")

            elif opcao == "4":
                print("\n--- Consultar Saldo em Data Específica ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                momento = ler_data_hora()
                saldo = sistema.consultar_saldo(id_cliente, momento)
                print(f"\nSaldo do cliente {id_cliente} até {momento.strftime('%d/%m/%Y %H:%M')}: R$ {saldo:.2f}")

            elif opcao == "5":
                print("\n--- Lista de Contas ---")
                contas = sistema.listar_contas()
                if not contas:
                    print("Nenhuma conta cadastrada ainda.")
                else:
                    for conta in contas:
                        print(f"  ID: {conta.id_cliente:<15} | Nome: {conta.nome:<25} | Saldo: R$ {conta.saldo_atual:.2f}")

            elif opcao == "0":
                print("\nEncerrando o sistema. Até logo!")
                break

            else:
                print("Opção inválida. Digite um número de 0 a 5.")

        except ValueError as e:
            print(f"\nErro: {e}")
        except Exception as e:
            print(f"\nErro inesperado: {e}")


if __name__ == "__main__":
    main()

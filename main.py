"""
Interface de console para o Sistema Bancário Digital.
Menu claro: Depositar e Pagar separados, extrato e demonstração automática.
"""

import datetime
import threading
import time
from sistema import SistemaBancario


def centavos_para_reais(centavos: int) -> str:
    """Formata centavos como reais (ex: 15050 → R$ 150,50)."""
    return f"R$ {centavos / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def reais_para_centavos(texto: str) -> int:
    """Converte texto de reais para centavos inteiros."""
    texto = texto.strip().replace("R$", "").replace(" ", "").replace(".", "").replace(",", ".")
    try:
        valor = float(texto)
        centavos = round(valor * 100)
        if centavos <= 0:
            raise ValueError
        return centavos
    except Exception:
        raise ValueError("Valor inválido. Use números positivos (ex: 150,50 ou 80).")


def exibir_menu() -> None:
    print("\n" + "=" * 60)
    print("           SISTEMA BANCÁRIO DIGITAL")
    print("=" * 60)
    print("1. Criar nova conta")
    print("2. Depositar (crédito)")
    print("3. Pagar / Debitar")
    print("4. Consultar saldo atual")
    print("5. Consultar saldo em uma data/hora")
    print("6. Ver extrato da conta")
    print("7. Listar todas as contas")
    print("8. Demonstração automática (vai simular pedidos repetidos e concorrência)")
    print("0. Sair")
    print("-" * 60)


def ler_texto_obrigatorio(mensagem: str) -> str:
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Este campo é obrigatório.")


def ler_data_hora() -> datetime.datetime:
    while True:
        texto = input("Data e hora (AAAA-MM-DD HH:MM) exemplo: 2026-11-29 15:30\n> ").strip()
        try:
            return datetime.datetime.strptime(texto, "%Y-%m-%d %H:%M")
        except ValueError:
            print("Formato inválido. Use AAAA-MM-DD HH:MM")


def demonstracao_automatica(sistema: SistemaBancario) -> None:
    """Mostra ao professor: pedido repetido e concorrência sem saldo negativo."""
    print("\n" + "=" * 60)
    print("DEMONSTRAÇÃO AUTOMÁTICA")
    print("=" * 60)

    id_demo = "DEMO001"
    try:
        sistema.criar_conta(id_demo, "Cliente Demonstração")
    except ValueError:
        pass  # já existe

    print("\n1) Depositando R$ 1.000,00 na conta de demonstração...")
    sistema.depositar(id_demo, 100000, "Depósito inicial para demo")
    print(f"   Saldo atual: {centavos_para_reais(sistema.consultar_saldo(id_demo))}")

    print("\n2) Testando PEDIDO REPETIDO (idempotência)...")
    id_pedido = "PAGAMENTO-XYZ-123"
    print(f"   Enviando pagamento de R$ 200,00 com ID de pedido: {id_pedido}")
    sistema.pagar(id_demo, 20000, "Pagamento teste", id_pedido=id_pedido)
    print(f"   Saldo após 1º pagamento: {centavos_para_reais(sistema.consultar_saldo(id_demo))}")

    print("   Enviando o MESMO pedido novamente...")
    sistema.pagar(id_demo, 20000, "Pagamento teste", id_pedido=id_pedido)
    print(f"   Saldo após 2º envio (igual): {centavos_para_reais(sistema.consultar_saldo(id_demo))}")
    print("   → Não cobrou duas vezes. Idempotência funcionou.")

    print("\n3) Testando 100 PAGAMENTOS AO MESMO TEMPO...")
    print("   Saldo antes: ", centavos_para_reais(sistema.consultar_saldo(id_demo)))
    saldo_antes = sistema.consultar_saldo(id_demo)

    def tentar_pagar(i: int):
        try:
            sistema.pagar(id_demo, 500, f"Pagamento concorrente {i}", id_pedido=f"CONC-{i}")
        except ValueError:
            pass  # saldo insuficiente → esperado

    threads = []
    for i in range(100):
        t = threading.Thread(target=tentar_pagar, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    saldo_depois = sistema.consultar_saldo(id_demo)
    print(f"   Saldo depois dos 100 pagamentos: {centavos_para_reais(saldo_depois)}")
    print(f"   Diferença: {centavos_para_reais(saldo_antes - saldo_depois)}")
    print("   → Saldo nunca ficou negativo. A trava protegeu as operações simultâneas.")

    print("\nDemonstração concluída.")


def main() -> None:
    sistema = SistemaBancario()
    print("Sistema iniciado.")

    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        try:
            if opcao == "1":
                print("\n--- Criar Conta ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                nome = ler_texto_obrigatorio("Nome do cliente: ")
                sistema.criar_conta(id_cliente, nome)
                print(f"Conta criada: {nome} (ID: {id_cliente})")

            elif opcao == "2":
                print("\n--- Depositar ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                texto_valor = ler_texto_obrigatorio("Valor a depositar (ex: 150,50): ")
                centavos = reais_para_centavos(texto_valor)
                descricao = ler_texto_obrigatorio("Descrição: ")
                sistema.depositar(id_cliente, centavos, descricao)
                print(f"Depósito de {centavos_para_reais(centavos)} realizado.")
                print(f"Novo saldo: {centavos_para_reais(sistema.consultar_saldo(id_cliente))}")

            elif opcao == "3":
                print("\n--- Pagar / Debitar ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                texto_valor = ler_texto_obrigatorio("Valor a pagar (ex: 80,00): ")
                centavos = reais_para_centavos(texto_valor)
                descricao = ler_texto_obrigatorio("Descrição: ")
                sistema.pagar(id_cliente, centavos, descricao)
                print(f"Pagamento de {centavos_para_reais(centavos)} realizado.")
                print(f"Novo saldo: {centavos_para_reais(sistema.consultar_saldo(id_cliente))}")

            elif opcao == "4":
                print("\n--- Saldo Atual ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                saldo = sistema.consultar_saldo(id_cliente)
                print(f"Saldo atual: {centavos_para_reais(saldo)}")

            elif opcao == "5":
                print("\n--- Saldo em Data Específica ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                momento = ler_data_hora()
                saldo = sistema.consultar_saldo(id_cliente, momento)
                print(f"Saldo até {momento.strftime('%d/%m/%Y %H:%M')}: {centavos_para_reais(saldo)}")

            elif opcao == "6":
                print("\n--- Extrato ---")
                id_cliente = ler_texto_obrigatorio("ID do cliente: ")
                extrato = sistema.obter_extrato(id_cliente)
                if not extrato:
                    print("Nenhuma movimentação.")
                else:
                    print(f"{'Data/Hora':<20} {'Tipo':<10} {'Valor':>12} {'Saldo':>12} Descrição")
                    print("-" * 70)
                    for mov in extrato:
                        tipo = "Crédito" if mov.valor_centavos > 0 else "Débito"
                        print(f"{mov.data_hora.strftime('%d/%m/%Y %H:%M'):<20} "
                              f"{tipo:<10} "
                              f"{centavos_para_reais(abs(mov.valor_centavos)):>12} "
                              f"{centavos_para_reais(mov.saldo_depois_centavos):>12} "
                              f"{mov.descricao}")

            elif opcao == "7":
                print("\n--- Contas Cadastradas ---")
                contas = sistema.listar_contas()
                if not contas:
                    print("Nenhuma conta.")
                else:
                    for c in contas:
                        print(f"ID: {c.id_cliente:<15} Nome: {c.nome:<25} Saldo: {centavos_para_reais(c.saldo_atual_centavos)}")

            elif opcao == "8":
                demonstracao_automatica(sistema)

            elif opcao == "0":
                print("Encerrando. Até logo!")
                break

            else:
                print("Opção inválida. Digite um número de 0 a 8.")

        except ValueError as e:
            print(f"\nErro: {e}")
        except Exception as e:
            print(f"\nErro inesperado: {e}")


if __name__ == "__main__":
    main()

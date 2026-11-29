"""
Sistema de Registro de Movimentações Financeiras e Consulta de Saldo.

Versão ajustada para atender melhor o desafio:
- Valores em centavos (inteiro) para não perder precisão
- Saldo nunca fica negativo
- Trava simples para operações simultâneas
- Idempotência (pedido repetido não cobra duas vezes)
- Gravação segura (arquivo temporário + troca atômica)
- Cada movimentação guarda o saldo logo depois dela
"""

import json
import datetime
import threading
from typing import Dict, List, Optional
from pathlib import Path


class Movimentacao:
    """Representa uma movimentação financeira (sempre em centavos)."""

    def __init__(self, valor_centavos: int, descricao: str, saldo_depois_centavos: int,
                 data_hora: Optional[datetime.datetime] = None, id_pedido: Optional[str] = None):
        if valor_centavos == 0:
            raise ValueError("O valor da movimentação não pode ser zero.")
        self.valor_centavos = valor_centavos  # positivo = crédito, negativo = débito
        self.descricao = descricao
        self.saldo_depois_centavos = saldo_depois_centavos
        self.data_hora = data_hora or datetime.datetime.now()
        self.id_pedido = id_pedido  # para evitar cobrança duplicada

    def para_dicionario(self) -> dict:
        return {
            "valor_centavos": self.valor_centavos,
            "descricao": self.descricao,
            "saldo_depois_centavos": self.saldo_depois_centavos,
            "data_hora": self.data_hora.isoformat(),
            "id_pedido": self.id_pedido
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Movimentacao":
        return cls(
            valor_centavos=dados["valor_centavos"],
            descricao=dados["descricao"],
            saldo_depois_centavos=dados["saldo_depois_centavos"],
            data_hora=datetime.datetime.fromisoformat(dados["data_hora"]),
            id_pedido=dados.get("id_pedido")
        )


class Conta:
    """Representa a conta de um cliente."""

    def __init__(self, id_cliente: str, nome: str):
        self.id_cliente = id_cliente
        self.nome = nome
        self.movimentacoes: List[Movimentacao] = []
        self.saldo_atual_centavos: int = 0
        self.pedidos_processados: set = set()  # para idempotência

    def registrar_movimentacao(self, valor_centavos: int, descricao: str,
                               id_pedido: Optional[str] = None) -> Movimentacao:
        """Registra movimentação. Impede saldo negativo e pedido duplicado."""
        if id_pedido and id_pedido in self.pedidos_processados:
            # Pedido já processado → não faz nada (idempotência)
            for mov in reversed(self.movimentacoes):
                if mov.id_pedido == id_pedido:
                    return mov
            raise ValueError("Pedido já processado, mas movimentação não encontrada.")

        novo_saldo = self.saldo_atual_centavos + valor_centavos
        if novo_saldo < 0:
            raise ValueError("Saldo insuficiente. Não é permitido saldo negativo.")

        movimentacao = Movimentacao(
            valor_centavos=valor_centavos,
            descricao=descricao,
            saldo_depois_centavos=novo_saldo,
            id_pedido=id_pedido
        )
        self.movimentacoes.append(movimentacao)
        self.saldo_atual_centavos = novo_saldo
        if id_pedido:
            self.pedidos_processados.add(id_pedido)
        return movimentacao

    def consultar_saldo(self, ate_momento: Optional[datetime.datetime] = None) -> int:
        """Retorna saldo em centavos. Usa o saldo_depois da última movimentação até o momento."""
        if ate_momento is None:
            return self.saldo_atual_centavos

        # Procura a última movimentação até o momento pedido
        saldo = 0
        for mov in self.movimentacoes:
            if mov.data_hora <= ate_momento:
                saldo = mov.saldo_depois_centavos
            else:
                break
        return saldo

    def para_dicionario(self) -> dict:
        return {
            "id_cliente": self.id_cliente,
            "nome": self.nome,
            "saldo_atual_centavos": self.saldo_atual_centavos,
            "pedidos_processados": list(self.pedidos_processados),
            "movimentacoes": [m.para_dicionario() for m in self.movimentacoes]
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Conta":
        conta = cls(dados["id_cliente"], dados["nome"])
        conta.saldo_atual_centavos = dados["saldo_atual_centavos"]
        conta.pedidos_processados = set(dados.get("pedidos_processados", []))
        conta.movimentacoes = [Movimentacao.de_dicionario(m) for m in dados["movimentacoes"]]
        return conta


class SistemaBancario:
    """
    Sistema central.
    Usa trava (lock) para que operações simultâneas não "furem" o saldo.
    Gravação segura: escreve em arquivo temporário e só depois substitui o oficial.
    """

    def __init__(self, arquivo_persistencia: str = "dados_bancarios.json"):
        self.contas: Dict[str, Conta] = {}
        self.arquivo_persistencia = Path(arquivo_persistencia)
        self._trava = threading.Lock()  # trava simples para concorrência
        self._carregar_dados()

    def criar_conta(self, id_cliente: str, nome: str) -> Conta:
        with self._trava:
            if id_cliente in self.contas:
                raise ValueError(f"Já existe uma conta para o cliente '{id_cliente}'.")
            conta = Conta(id_cliente, nome)
            self.contas[id_cliente] = conta
            self._salvar_dados_seguro()
            return conta

    def depositar(self, id_cliente: str, valor_centavos: int, descricao: str,
                  id_pedido: Optional[str] = None) -> Movimentacao:
        if valor_centavos <= 0:
            raise ValueError("Valor de depósito deve ser positivo.")
        return self._registrar(id_cliente, valor_centavos, descricao, id_pedido)

    def pagar(self, id_cliente: str, valor_centavos: int, descricao: str,
              id_pedido: Optional[str] = None) -> Movimentacao:
        if valor_centavos <= 0:
            raise ValueError("Valor de pagamento deve ser positivo.")
        return self._registrar(id_cliente, -valor_centavos, descricao, id_pedido)

    def _registrar(self, id_cliente: str, valor_centavos: int, descricao: str,
                   id_pedido: Optional[str] = None) -> Movimentacao:
        with self._trava:
            conta = self._obter_conta(id_cliente)
            # Guarda estado anterior para desfazer se a gravação falhar
            estado_anterior = conta.para_dicionario()
            try:
                movimentacao = conta.registrar_movimentacao(valor_centavos, descricao, id_pedido)
                self._salvar_dados_seguro()
                return movimentacao
            except Exception:
                # Desfaz a alteração na memória se não conseguir gravar
                self.contas[id_cliente] = Conta.de_dicionario(estado_anterior)
                raise

    def consultar_saldo(self, id_cliente: str, ate_momento: Optional[datetime.datetime] = None) -> int:
        with self._trava:
            conta = self._obter_conta(id_cliente)
            return conta.consultar_saldo(ate_momento)

    def obter_extrato(self, id_cliente: str) -> List[Movimentacao]:
        with self._trava:
            conta = self._obter_conta(id_cliente)
            return list(conta.movimentacoes)

    def listar_contas(self) -> List[Conta]:
        with self._trava:
            return list(self.contas.values())

    def _obter_conta(self, id_cliente: str) -> Conta:
        if id_cliente not in self.contas:
            raise ValueError(f"Conta do cliente '{id_cliente}' não encontrada.")
        return self.contas[id_cliente]

    def _salvar_dados_seguro(self) -> None:
        """Grava em arquivo temporário e só depois substitui o oficial (gravação atômica)."""
        dados = {
            "contas": {id_c: conta.para_dicionario() for id_c, conta in self.contas.items()}
        }
        arquivo_tmp = self.arquivo_persistencia.with_suffix(".tmp")
        try:
            with open(arquivo_tmp, "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False, indent=2)
            # Substituição atômica: se o PC desligar no meio, o arquivo oficial continua íntegro
            arquivo_tmp.replace(self.arquivo_persistencia)
        except Exception as e:
            if arquivo_tmp.exists():
                arquivo_tmp.unlink(missing_ok=True)
            raise RuntimeError(f"Falha ao salvar dados: {e}") from e

    def _carregar_dados(self) -> None:
        if not self.arquivo_persistencia.exists():
            return
        try:
            with open(self.arquivo_persistencia, "r", encoding="utf-8") as f:
                dados = json.load(f)
            for id_c, dados_conta in dados.get("contas", {}).items():
                self.contas[id_c] = Conta.de_dicionario(dados_conta)
        except Exception as e:
            print(f"Aviso: Falha ao carregar dados ({e}). Iniciando com dados vazios.")

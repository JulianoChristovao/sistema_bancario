"""
Sistema de Registro de Movimentações Financeiras e Consulta de Saldo.

Solução simples e clara para o desafio do banco digital.
Utiliza armazenamento em memória com persistência opcional em arquivo JSON.
Nomes e comentários em português para facilitar o entendimento.
"""

import json
import datetime
from typing import Dict, List, Optional
from pathlib import Path


class Movimentacao:
    """Representa uma movimentação financeira (crédito ou débito)."""

    def __init__(self, valor: float, descricao: str, data_hora: Optional[datetime.datetime] = None):
        if valor == 0:
            raise ValueError("O valor da movimentação não pode ser zero.")
        self.valor = valor  # Positivo = crédito, Negativo = débito
        self.descricao = descricao
        self.data_hora = data_hora or datetime.datetime.now()

    def para_dicionario(self) -> dict:
        return {
            "valor": self.valor,
            "descricao": self.descricao,
            "data_hora": self.data_hora.isoformat()
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Movimentacao":
        return cls(
            valor=dados["valor"],
            descricao=dados["descricao"],
            data_hora=datetime.datetime.fromisoformat(dados["data_hora"])
        )


class Conta:
    """Representa a conta de um cliente com suas movimentações e saldo."""

    def __init__(self, id_cliente: str, nome: str):
        self.id_cliente = id_cliente
        self.nome = nome
        self.movimentacoes: List[Movimentacao] = []
        self.saldo_atual: float = 0.0

    def registrar_movimentacao(self, valor: float, descricao: str) -> Movimentacao:
        """Registra uma nova movimentação e atualiza o saldo."""
        movimentacao = Movimentacao(valor, descricao)
        self.movimentacoes.append(movimentacao)
        self.saldo_atual += valor
        return movimentacao

    def consultar_saldo(self, ate_momento: Optional[datetime.datetime] = None) -> float:
        """
        Consulta o saldo consolidado.
        Se ate_momento for informado, calcula o saldo até aquele momento.
        Caso contrário, retorna o saldo atual.
        """
        if ate_momento is None:
            return self.saldo_atual

        saldo = 0.0
        for mov in self.movimentacoes:
            if mov.data_hora <= ate_momento:
                saldo += mov.valor
        return saldo

    def para_dicionario(self) -> dict:
        return {
            "id_cliente": self.id_cliente,
            "nome": self.nome,
            "saldo_atual": self.saldo_atual,
            "movimentacoes": [m.para_dicionario() for m in self.movimentacoes]
        }

    @classmethod
    def de_dicionario(cls, dados: dict) -> "Conta":
        conta = cls(dados["id_cliente"], dados["nome"])
        conta.saldo_atual = dados["saldo_atual"]
        conta.movimentacoes = [Movimentacao.de_dicionario(m) for m in dados["movimentacoes"]]
        return conta


class SistemaBancario:
    """
    Sistema central que gerencia as contas e movimentações.
    Em um ambiente real, esta classe seria a interface com um banco de dados
    transacional (ex: PostgreSQL) para garantir consistência.
    """

    def __init__(self, arquivo_persistencia: str = "dados_bancarios.json"):
        self.contas: Dict[str, Conta] = {}
        self.arquivo_persistencia = Path(arquivo_persistencia)
        self._carregar_dados()

    def criar_conta(self, id_cliente: str, nome: str) -> Conta:
        """Cria uma nova conta para o cliente."""
        if id_cliente in self.contas:
            raise ValueError(f"Já existe uma conta para o cliente '{id_cliente}'.")
        conta = Conta(id_cliente, nome)
        self.contas[id_cliente] = conta
        self._salvar_dados()
        return conta

    def registrar_movimentacao(self, id_cliente: str, valor: float, descricao: str) -> Movimentacao:
        """Registra uma movimentação (crédito ou débito) na conta do cliente."""
        conta = self._obter_conta(id_cliente)
        movimentacao = conta.registrar_movimentacao(valor, descricao)
        self._salvar_dados()
        return movimentacao

    def consultar_saldo(self, id_cliente: str, ate_momento: Optional[datetime.datetime] = None) -> float:
        """Consulta o saldo consolidado do cliente, opcionalmente em um momento específico."""
        conta = self._obter_conta(id_cliente)
        return conta.consultar_saldo(ate_momento)

    def listar_contas(self) -> List[Conta]:
        """Lista todas as contas cadastradas."""
        return list(self.contas.values())

    def _obter_conta(self, id_cliente: str) -> Conta:
        if id_cliente not in self.contas:
            raise ValueError(f"Conta do cliente '{id_cliente}' não encontrada.")
        return self.contas[id_cliente]

    def _salvar_dados(self) -> None:
        """Persiste os dados em arquivo JSON (simulação de persistência)."""
        dados = {
            "contas": {id_c: conta.para_dicionario() for id_c, conta in self.contas.items()}
        }
        try:
            with open(self.arquivo_persistencia, "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Aviso: Falha ao salvar dados ({e}). Os dados estão apenas em memória.")

    def _carregar_dados(self) -> None:
        """Carrega os dados do arquivo JSON, se existir."""
        if not self.arquivo_persistencia.exists():
            return
        try:
            with open(self.arquivo_persistencia, "r", encoding="utf-8") as f:
                dados = json.load(f)
            for id_c, dados_conta in dados.get("contas", {}).items():
                self.contas[id_c] = Conta.de_dicionario(dados_conta)
        except Exception as e:
            print(f"Aviso: Falha ao carregar dados ({e}). Iniciando com dados vazios.")

"""
Sistema de logging centralizado do projeto.

Este módulo fornece funções de logging que encapsulam print().
O uso direto de print() aqui é apropriado pois este é o sistema de logging central.
Todos os outros módulos devem usar log_info() e log_erro() em vez de print().
"""
import sys


def _imprimir(mensagem):
    texto = str(mensagem)
    try:
        print(texto)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        print(texto.encode(encoding, errors="backslashreplace").decode(encoding))

def log_info(mensagem):
    _imprimir(mensagem)

def log_erro(e):
    _imprimir(f"[Erro] {e}")

def log_erro_critico(e):
    _imprimir(f"[Erro Crítico] {e}")

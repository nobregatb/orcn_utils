"""
Sistema de logging centralizado do projeto.

Este módulo fornece funções de logging que encapsulam print().
O uso direto de print() aqui é apropriado pois este é o sistema de logging central.
Todos os outros módulos devem usar log_info() e log_erro() em vez de print().
"""
import sys
from contextlib import contextmanager
from contextvars import ContextVar


_silenciar_info = ContextVar("silenciar_logs_info", default=False)


def _imprimir(mensagem):
    texto = str(mensagem)
    try:
        print(texto)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        print(texto.encode(encoding, errors="backslashreplace").decode(encoding))


def log_info(mensagem):
    if not _silenciar_info.get():
        _imprimir(mensagem)


def log_progresso(mensagem):
    _imprimir(mensagem)


def log_erro(e):
    _imprimir(f"[Erro] {e}")


def log_erro_critico(e):
    _imprimir(f"[Erro Crítico] {e}")


@contextmanager
def silenciar_logs_info():
    """Silencia informações no escopo atual sem remover as chamadas de log."""
    token = _silenciar_info.set(True)
    try:
        yield
    finally:
        _silenciar_info.reset(token)

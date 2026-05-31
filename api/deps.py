from fastapi import Request

from client.base import CerbereClientProtocol
from client.cerbere_client import CerbereAPIClient
from client.mock_client import MockCerbereClient
from config import settings


def get_cerbere_client() -> CerbereClientProtocol:
    if settings.demo_mode:
        return MockCerbereClient()
    return CerbereAPIClient()


def get_graph(request: Request):
    return request.app.state.graph


def get_retriever(request: Request):
    return request.app.state.retriever


def get_rag(request: Request):
    return request.app.state.rag

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import select

from . import models
from .database import Base, SessionLocal, engine
from .routers import auth, comunicados
from .security import gerar_hash
from .error_handlers import (
    http_exception_handler,
    validation_exception_handler,
    unexpected_exception_handler,
)

USUARIOS_INICIAIS = [
    ("Administrador ConnectPlus", "admin@connectplus.com", "admin123", models.ADMINISTRADOR),
    ("Administrador 2 ConnectPlus", "admin2@connectplus.com", "admin2123", models.ADMINISTRADOR),
    ("Colaborador ConnectPlus", "colaborador@connectplus.com", "colab123", models.COLABORADOR),
]


def criar_usuarios_iniciais():
    """Contas pré-cadastradas para a demonstração (sem cadastro público)."""
    with SessionLocal() as db:
        for nome, email, senha, perfil in USUARIOS_INICIAIS:
            if db.scalar(select(models.Usuario).where(models.Usuario.email == email)) is None:
                db.add(models.Usuario(nome=nome, email=email, senha_hash=gerar_hash(senha), perfil=perfil))
        db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    criar_usuarios_iniciais()
    yield


app = FastAPI(
    title="Central de Comunicados Corporativos - ConnectPlus",
    description=(
        "API para publicação e consulta de comunicados internos.\n\n"
        "**Autenticação:** a API usa JWT (Bearer). Faça login em `POST /auth/login` "
        "(o e-mail vai no campo `username`), clique em **Authorize** e informe e-mail e senha.\n\n"
        "**Perfis:** `administrador` publica comunicados e edita/exclui apenas os próprios; "
        "`colaborador` apenas consulta.\n\n"
        "**Erros:** todas as falhas seguem o formato `{\"error\": {\"code\", \"message\", \"details\"}}`."
    ),
    version="1.1.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Autenticação", "description": "Login e identificação do usuário."},
        {"name": "Comunicados", "description": "Publicação, consulta, atualização e exclusão de comunicados."},
    ],
)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unexpected_exception_handler)

app.include_router(auth.router)
app.include_router(comunicados.router)

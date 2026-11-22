# ConnectPlus — Central de Comunicados Corporativos

API REST desenvolvida em Python com FastAPI para autenticação de usuários e gerenciamento de comunicados internos.

**Versão:** 1.1.0

## Tecnologias

- Python 3.12+
- FastAPI e Uvicorn
- SQLAlchemy 2
- SQLite
- Pydantic 2
- JWT (PyJWT) e bcrypt
- Pytest e HTTPX
- Swagger/OpenAPI

## Estrutura do projeto

```text
ConnectPlus_3a_entrega/
├── app/
│   ├── routers/             # Rotas de autenticação e comunicados
│   ├── main.py              # Inicialização da aplicação e OpenAPI
│   ├── models.py            # Entidades do banco
│   ├── schemas.py           # Contratos e validações
│   ├── database.py          # Conexão e sessões
│   ├── deps.py              # Dependências de autenticação/autorização
│   ├── security.py          # Hash de senha e JWT
│   └── error_handlers.py    # Respostas padronizadas de erro
├── tests/                   # Testes automatizados
├── docs/                    # Documentação complementar
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Requisitos

- Python 3.12 ou superior
- pip

## Instalação e execução local

No terminal, entre na pasta do projeto

```bash
python -m venv .venv
```

Windows:
```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:
```bash
source .venv/bin/activate
```

Instale as dependências:
```bash
pip install -r requirements.txt
```

Configure as variáveis de ambiente. Copie `.env.example` para `.env` e defina uma chave aleatória para `SECRET_KEY`. O arquivo `.env` não deve ser enviado ao GitHub. Para carregar o `.env` automaticamente, instale `python-dotenv` e use-o no ambiente, ou configure as variáveis diretamente no sistema/IDE.

Inicie a API:
```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## Perfis e permissões

| Perfil | Permissões |
|---|---|
| Administrador | Publicar comunicados; consultar todos; editar e excluir apenas os próprios |
| Colaborador | Consultar comunicados e seus próprios dados |

### Contas de demonstração (somente ambiente local)

Ao iniciar, a aplicação cria automaticamente as contas abaixo, apenas para testes e demonstração:

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@connectplus.com | admin123 |
| Administrador 2 | admin2@connectplus.com | admin2123 |
| Colaborador | colaborador@connectplus.com | colab123 |5

Essas credenciais são fictícias e **não devem ser usadas em produção**. Antes de qualquer publicação real, troque ou remova essas contas.

## Endpoints

| Método | Endpoint | Acesso | Resultado esperado |
|---|---|---|---|
| POST | `/auth/login` | Público | Gera token JWT |
| GET | `/auth/me` | Autenticado | Retorna usuário atual |
| POST | `/comunicados` | Administrador | Cria comunicado (201) |
| GET | `/comunicados` | Autenticado | Lista comunicados |
| GET | `/comunicados/{comunicado_id}` | Autenticado | Consulta comunicado |
| PUT | `/comunicados/{comunicado_id}` | Administrador autor | Atualiza comunicado |
| DELETE | `/comunicados/{comunicado_id}` | Administrador autor | Exclui comunicado (204) |

Para autenticar no Swagger, execute `/auth/login`, copie `access_token` e use o botão **Authorize** com o token Bearer. O login recebe o e-mail no campo `username`.

## Regras de negócio

- Usuários precisam estar autenticados para consultar os dados protegidos.
- Apenas administradores podem publicar, editar ou excluir comunicados.
- Um administrador só pode editar ou excluir comunicados criados por ele.
- O autor do comunicado é obtido pelo token, nunca pelo corpo da requisição.
- Campos extras como `autor_id` e `perfil` são rejeitados nos schemas.
- Senhas e hashes não são expostos nas respostas.
- Título e conteúdo não podem ser vazios ou conter apenas espaços.
- Título possui limite de 200 caracteres; conteúdo, 10.000 caracteres.
- Atualizações precisam informar ao menos um campo válido.

## Padrão de respostas HTTP

| Código | Significado |
|---|---|
| 200 | Operação concluída |
| 201 | Recurso criado |
| 204 | Recurso excluído |
| 401 | Não autenticado ou credenciais inválidas |
| 403 | Autenticado, mas sem permissão |
| 404 | Recurso não encontrado |
| 422 | Dados enviados inválidos |
| 500 | Erro interno |

Erros seguem o formato `error.code` e `error.message`. Erros de validação também apresentam `error.details`.

Exemplo:
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Comunicado não encontrado"
  }
}
```

## Testes automatizados

Execute:
```bash
python -m pytest -v
```

Os testes usam um banco SQLite temporário, separado do banco de desenvolvimento. A suíte inclui autenticação, autorização, operações CRUD, persistência, validação e formato padronizado de erros.

**Critério da entrega:** no mínimo 15 testes aprovados. 32 testes aprovados exibida pelo Pytest na evidência e no relatório final.

## Melhorias implementadas nesta versão

1. **Validação:** remoção de espaços externos, limites de tamanho e bloqueio de atualização vazia.
2. **Erros:** handlers centralizados para HTTP, validação e falhas inesperadas.
3. **Configuração e organização:** segredo JWT por variável de ambiente em produção, documentação ampliada e arquivos Docker.

## Deploy com Docker

Crie um `.env` na pasta do projeto com uma chave forte:
```env
SECRET_KEY=COLOQUE_AQUI_UMA_CHAVE_ALEATORIA_LONGA
```

Execute:
```bash
docker compose up --build -d
```

A API ficará disponível na porta 8000. O volume `connectplus_data` mantém o banco SQLite entre reinicializações do contêiner. Em hospedagens com armazenamento efêmero, configure um volume persistente ou use um banco gerenciado.

## Segurança

- Nunca publique o arquivo `.env`.
- Nunca envie tokens, senhas ou chaves para o GitHub.
- Use `ENVIRONMENT=production` e uma `SECRET_KEY` exclusiva no deploy.
- As credenciais demonstrativas não devem ser usadas em produção.


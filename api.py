import uuid
from typing import Annotated
from sqlmodel import Field, Session, SQLModel, create_engine, select
from fastapi import Depends, FastAPI, HTTPException, Query
from datetime import date, datetime

# Tabelas da base de dados
class Usuario(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    username: str = Field(index=True, unique=True, nullable=False)
    email: str = Field(index=True, unique=True, nullable=False)
    nome: str = Field(nullable=False)
    surname: str = Field(nullable=False)
    perfil: str = Field(nullable=False) # secretaria, admin, aluno
    senha_hash: str = Field(nullable=False)

class Instituicao(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    nome: str = Field(nullable=False)
    email: str = Field(index=True, unique=True, nullable=False)
    telefone: str = Field(nullable=False)
    tipo_instituicao: str = Field(nullable=False)
    descricao: str = Field(nullable=False)
    localizacao: str = Field(nullable=False)
    user_id: uuid.UUID = Field(foreign_key="usuario.id", nullable=False)
    

class Aluno(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    nome_completo: str = Field(nullable=False)
    data_nascimento: date = Field(nullable=False)
    numero_identificacao: str = Field(nullable=False)
    email: str = Field(index=True, unique=True, nullable=False)
    ciclo_atual: str = Field(nullable=False)
    instituicao_id: uuid.UUID = Field(foreign_key="instituicao.id", nullable=False)

class Historico_Academico(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    disciplina: str = Field(nullable=False)
    nota: str = Field(index=True, unique=True, nullable=False)
    situacao_final: str = Field(nullable=False)
    classe_atual: str = Field(nullable=False)
    aluno_id: uuid.UUID = Field(foreign_key="aluno.id", nullable=False)

class Declaracao(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    tipo_declaracao: str = Field(nullable=False)
    finalidade: str = Field(nullable=False)
    estado: str = Field(nullable=False)
    data_emissao: date =  Field(nullable=False)
    aluno_id: uuid.UUID = Field(foreign_key="aluno.id", nullable=False)
    historico_academico_id: uuid.UUID = Field(foreign_key="historico_academico.id", nullable=False)
    usuario_id: uuid.UUID = Field(foreign_key="usuario.id", nullable=False)

class Certificado(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    data_emissao: date = Field(nullable=False)
    codigo_validacao: str= Field(index=True, unique=True, nullable=False)
    observacoes: str = Field(nullable=False)
    estado: str = Field(nullable=False)
    aluno_id: uuid.UUID = Field(foreign_key="aluno.id", nullable=False)
    usuario_id: uuid.UUID = Field(foreign_key="usuario.id", nullable=False)

class Solicitacao_Transferencia(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    motivo: str = Field(nullable=False)
    data_transfrencia: date = Field(nullable=False)
    estado: str = Field(nullable=False)
    documentos_necessarios: str = Field(nullable=False)
    instituicao_id: uuid.UUID = Field(foreign_key="instituicao.id", nullable=False)
    aluno_id: uuid.UUID = Field(foreign_key="aluno.id", nullable=False)


##### CONFIGURACAO DA BASE DE DADOS####

db_file = "database.db"
url = f"sqlite:///{db_file}"

engine = create_engine(url, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session: 
        yield session

DBSession = Annotated[Session, Depends(get_session)]
app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

#### Usuario APIENDPOINTS ###

@app.post("/usuarios", response_model=Usuario)
def criar_usuario(usuario: Usuario, session: DBSession):
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario

@app.get("/usuarios", response_model=list[Usuario])
def listar_usuarios(session: DBSession):
    return session.exec(select(Usuario)).all()

@app.get("/usuarios/{usuario_id}", response_model=Usuario)
def buscar_usuario(usuario_id: uuid.UUID, session: DBSession):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario

@app.patch("/usuarios/{id}", response_model=Usuario)
def atualizar_usuario(id: uuid.UUID, dados: Usuario, session: DBSession):
    u = session.get(Usuario, id)
    
    # if not usuario:
    #     raise HTTPException(status_code=404, detail="Usuário não encontrado")

    # for key, value in dados.dict(exclude_unset=True).items():
    #     setattr(usuario, key, value)

    # session.add(usuario)
    # session.commit()
    # session.refresh(usuario)
    # return usuario
    if not u:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado")
    u = u.model_dump(exclude_unset=True)
    u.sqlmodel_update(dados)
    session.add(u)
    session.commit()
    session.refresh(u)
    return u

@app.delete("/usuarios/{usuario_id}")
def deletar_usuario(usuario_id: uuid.UUID, session: DBSession):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    session.delete(usuario)
    session.commit()
    return {"mensagem": "Usuário removido com sucesso"}

#### INSTITUICAO APIENDPOINTS ###

@app.post("/instituicoes", response_model=Instituicao)
def criar_instituicao(instituicao: Instituicao, session: DBSession):
    session.add(instituicao)
    session.commit()
    session.refresh(instituicao)
    return instituicao

@app.get("/instituicoes", response_model=list[Instituicao])
def listar_instituicoes(session: DBSession):
    return session.exec(select(Instituicao)).all()

@app.get("/instituicoes/{instituicao_id}", response_model=Instituicao)
def buscar_instituicao(instituicao_id: uuid.UUID, session: DBSession):
    instituicao = session.get(Instituicao, instituicao_id)
    if not instituicao:
        raise HTTPException(status_code=404, detail="Instituição não encontrada")
    return instituicao

@app.delete("/instituicoes/{instituicao_id}")
def deletar_instituicao(instituicao_id: uuid.UUID, session: DBSession):
    instituicao = session.get(Instituicao, instituicao_id)
    if not instituicao:
        raise HTTPException(status_code=404, detail="Instituição não encontrada")

    session.delete(instituicao)
    session.commit()
    return {"mensagem": "Instituição removida"}

@app.post("/alunos", response_model=Aluno)
def criar_aluno(aluno: Aluno, session: DBSession):
    session.add(aluno)
    session.commit()
    session.refresh(aluno)
    return aluno


#### ALUNO APIENDPOINTS ###

@app.get("/alunos", response_model=list[Aluno])
def listar_alunos(session: DBSession):
    return session.exec(select(Aluno)).all()

@app.get("/alunos/{aluno_id}", response_model=Aluno)
def buscar_aluno(aluno_id: uuid.UUID, session: DBSession):
    aluno = session.get(Aluno, aluno_id)
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    return aluno

@app.delete("/alunos/{aluno_id}")
def deletar_aluno(aluno_id: uuid.UUID, session: DBSession):
    aluno = session.get(Aluno, aluno_id)
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")

    session.delete(aluno)
    session.commit()
    return {"mensagem": "Aluno removido com sucesso"}


#### HISTORICO_ACADEMICO APIENDPOINTS ###

@app.post("/historicos", response_model=Historico_Academico)
def criar_historico(historico: Historico_Academico, session: DBSession):
    session.add(historico)
    session.commit()
    session.refresh(historico)
    return historico

@app.get("/historicos", response_model=list[Historico_Academico])
def listar_historicos(session: DBSession):
    return session.exec(select(Historico_Academico)).all()

@app.get("/historicos/aluno/{aluno_id}", response_model=list[Historico_Academico])
def historico_por_aluno(aluno_id: uuid.UUID, session: DBSession):
    return session.exec(
        select(Historico_Academico).where(Historico_Academico.aluno_id == aluno_id)
    ).all()


#### DECLARACAO APIENDPOINTS ###

@app.post("/declaracoes", response_model=Declaracao)
def criar_declaracao(declaracao: Declaracao, session: DBSession):
    session.add(declaracao)
    session.commit()
    session.refresh(declaracao)
    return declaracao

@app.get("/declaracoes", response_model=list[Declaracao])
def listar_declaracoes(session: DBSession):
    return session.exec(select(Declaracao)).all()

@app.get("/declaracoes/aluno/{aluno_id}", response_model=list[Declaracao])
def declaracoes_por_aluno(aluno_id: uuid.UUID, session: DBSession):
    return session.exec(
        select(Declaracao).where(Declaracao.aluno_id == aluno_id)
    ).all()

#### CERTIFICADO APIENDPOINTS ###

@app.post("/certificados", response_model=Certificado)
def criar_certificado(certificado: Certificado, session: DBSession):
    session.add(certificado)
    session.commit()
    session.refresh(certificado)
    return certificado

@app.get("/certificados", response_model=list[Certificado])
def listar_certificados(session: DBSession):
    return session.exec(select(Certificado)).all()

@app.get("/certificados/aluno/{aluno_id}", response_model=list[Certificado])
def certificados_por_aluno(aluno_id: uuid.UUID, session: DBSession):
    return session.exec(
        select(Certificado).where(Certificado.aluno_id == aluno_id)
    ).all()

#### SOLICITACAO_TRANSFERENCIA APIENDPOINTS ###

@app.post("/transferencias", response_model=Solicitacao_Transferencia)
def criar_transferencia(transferencia: Solicitacao_Transferencia, session: DBSession):
    session.add(transferencia)
    session.commit()
    session.refresh(transferencia)
    return transferencia

@app.get("/transferencias", response_model=list[Solicitacao_Transferencia])
def listar_transferencias(session: DBSession):
    return session.exec(select(Solicitacao_Transferencia)).all()

@app.get("/transferencias/aluno/{aluno_id}", response_model=list[Solicitacao_Transferencia])
def transferencias_por_aluno(aluno_id: uuid.UUID, session: DBSession):
    return session.exec(
        select(Solicitacao_Transferencia).where(
            Solicitacao_Transferencia.aluno_id == aluno_id
        )
    ).all()


# Fim de codigo
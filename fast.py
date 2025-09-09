from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional
from datetime import datetime, date
import re

app = FastAPI()

#Validação de CPF

def validar_cpf(cpf: str) -> bool:
    # Remove pontos e traços
    cpf = re.sub(r'[^0-9]', '', cpf)
    if len(cpf) != 11:
        return False
    if cpf == cpf[0] * 11:
        return False
    # Validação simples de dígitos verificadores
    def calc_dig(cpf, dig):
        soma = sum(int(cpf[i]) * (dig - i) for i in range(dig - 1))
        resto = (soma * 10) % 11
        return 0 if resto == 10 else resto
    return int(cpf[9]) == calc_dig(cpf, 10) and int(cpf[10]) == calc_dig(cpf, 11)

def formatar_telefone(tel: str) -> str:
    #Recebe números e retorna no formato (XX)XXXXX-XXXX
    tel = re.sub(r'[^0-9]', '', tel)
    if len(tel) == 11:
        return f"({tel[:2]}){tel[2:7]}-{tel[7:]}"
    elif len(tel) == 10:
        return f"({tel[:2]}){tel[2:6]}-{tel[6:]}"
    else:
        return tel  # retorna "cru" se não tiver tamanho esperado

# Modelo de dados com validação
class Usuario(BaseModel):
    nome: str = Field(min_length=3, max_length=50)
    email: EmailStr
    cpf: str
    senha: str = Field(min_length=6, max_length=50)
    telefones: List[str] = Field(..., min_items=1, description="Lista de telefones, mínimo 1, segundo opcional")
    data_nascimento: date = Field(..., description="Data de nascimento no formato dd/mm/aaaa")

    @field_validator("cpf")
    def cpf_valido(cls, v):
        if not validar_cpf(v):
            raise ValueError("CPF inválido")
        return v

    @field_validator("telefones", mode="before")
    def telefones_validos(cls, v):
        if not isinstance(v, list):
            raise ValueError("Telefones deve ser uma lista")
        telefones_formatados = []
        padrao = r"^\(\d{2}\)\d{4,5}-\d{4}$"
        for tel in v:
            tel_formatado = formatar_telefone(tel)
            if not re.match(padrao, tel_formatado):
                raise ValueError("Telefone deve estar no formato (XX)XXXXX-XXXX")
            telefones_formatados.append(tel_formatado)
        return telefones_formatados

    @field_validator("data_nascimento", mode="before")
    def data_nascimento_formatada(cls, v):
        if isinstance(v, date):
            return v
        try:
            return datetime.strptime(v, "%d/%m/%Y").date()
        except Exception:
            raise ValueError("Data de nascimento deve estar no formato dd/mm/aaaa")

    def model_dump(self, *args, **kwargs):
        data = super().model_dump(*args, **kwargs)
        # Formata a data para dd/mm/aaaa ao serializar
        data["data_nascimento"] = self.data_nascimento.strftime("%d/%m/%Y")
        return data

# Banco de dados em memória (lista)
usuarios = []

# CREATE
@app.post("/usuarios")
def criar_usuario(usuario: Usuario):
    # Regra 1: email não pode ser duplicado
    for u in usuarios:
        if u.email == usuario.email:
            raise HTTPException(status_code=400, detail="Email já cadastrado")

    usuarios.append(usuario)
    return {"mensagem": "Usuário criado!", "usuario": usuario}

# READ (listar todos)
@app.get("/usuarios")
def listar_usuarios():
    return usuarios

# READ por ID
@app.get("/usuarios/{id}")
def obter_usuario(id: int):
    if id < len(usuarios):
        return usuarios[id]
    raise HTTPException(status_code=404, detail="Usuário não encontrado")

# UPDATE
@app.put("/usuarios/{id}")
def atualizar_usuario(id: int, usuario: Usuario):
    if id >= len(usuarios):
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    usuario_atual = usuarios[id]

    # CPF não pode mudar
    if usuario.cpf != usuario_atual.cpf:
        raise HTTPException(status_code=400, detail="CPF não pode ser alterado")

    # Email não pode ser duplicado
    for i, u in enumerate(usuarios):
        if i != id and u.email == usuario.email:
            raise HTTPException(status_code=400, detail="Email já cadastrado")

    usuarios[id] = usuario
    return {"mensagem": "Usuário atualizado!", "usuario": usuario}

# DELETE
@app.delete("/usuarios/{id}")
def deletar_usuario(id: int):
    if id < len(usuarios):
        usuario = usuarios.pop(id)
        return {"mensagem": "Usuário deletado!", "usuario": usuario}
    raise HTTPException(status_code=404, detail="Usuário não encontrado")

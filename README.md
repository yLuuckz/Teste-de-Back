# API de Usuários com FastAPI

Essa é uma **API de cadastro de usuários** desenvolvida com **FastAPI**.  
Ela permite criar, ler, atualizar e deletar usuários, aplicando **regras de negócio** como:  

- CPF **imutável** e único  
- Email único  
- Senha mínima de 6 caracteres  
- Lista de telefones com **pelo menos 1 obrigatório e máximo 2**, formatados automaticamente  
- Limite de até 100 usuários cadastrados  

---

## 💻 Pré-requisitos

- Python 3.10 ou superior
- FastAPI
- Uvicorn
- Recomenda-se criar um **ambiente virtual**

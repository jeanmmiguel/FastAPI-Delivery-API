from models import  db
from fastapi import Depends, HTTPException
from sqlalchemy.orm import sessionmaker, Session
from models import Usuario
from jose import jwt, JWTError
from main import bcrypt_context , SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, oauth2_schema
def pegar_sessao():
    Session = sessionmaker(bind=db)
    session = Session()
    
    return session


def verificar_token(token: str = Depends(oauth2_schema), session: Session = Depends(pegar_sessao)):
    try:
    #verificar se o token é valido
    # extrair o ID do usuário do token
        dic_info = jwt.decode(token, SECRET_KEY, ALGORITHM)
        id_usuario = dic_info("sub")
    except JWTError as erro:
            print(erro)
            raise HTTPException(status_code=401, detail="Acesso negado, verifique a validade do token")
    usuario = session.query(Usuario).filter(usuario.id==id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Acesso Inválido")
    return usuario
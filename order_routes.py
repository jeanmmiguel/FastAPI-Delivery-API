from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import pegar_sessao, verificar_token
from schemas import PedidoSchema, ItemPedidoSchema, ResponsePedidoSchema
from models import Pedido, Usuario, ItemPedido
from typing import List

order_router = APIRouter(prefix="/order", tags=["Orders"], dependencies=[verificar_token])

@order_router.get("/") #decorator atribui funcionalidade nova para a função
async def pedidos():
    """
    Rota padrão de pedidos do sistema
    """
    return {"mensagem": "Você acessou a rota de pedidos"}

@order_router.post("/pedido")
async def criar_pedido(pedido_schema: PedidoSchema, session: Session = Depends(pegar_sessao)):
    novo_pedido = Pedido(usuario=pedido_schema.usuario)
    session.add(novo_pedido)
    session.commit()
    return {"mensagem": f"Pedido criado com sucesso. ID do pedido: {novo_pedido.id}" }

@order_router.post("/pedido/cancelar/{id_pedido}")
async def cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao),usuario: Usuario = Depends(verificar_token) ):
    #usuario.admin = True
    #usuario.id = pedido.usuario
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Você não tem autorização para realizar essa ação")
    pedido.status = "CANCELADO"
    session.commit()
    return {
        "Mensagem": f"Pedido número {pedido.id} cancelado com sucesso",
        "Pedido": pedido
    }
    
@order_router.get("/listar")
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    if not usuario.admin == False:
        raise HTTPException(status_code=403, detail="Você não tem acesso para acessar essa rota")
    else:
        pedidos = session.query(Pedido).all()
        return{
            "Pedidos": pedidos
        }

@order_router.post("pedido/adicionar-item/{id_pedido}")
async def adicionar_item_pedido(id_pedido: int,
                                item_pedido_schema: ItemPedidoSchema, 
                                session: Session = Depends(pegar_sessao), 
                                usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não existente")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não pode executar essa operação")
    item_pedido = ItemPedido(item_pedido_schema.quantidade, item_pedido_schema.sabor, 
                             item_pedido_schema.tamanho, item_pedido_schema.preco_unitario, 
                             id_pedido)
    
    session.add(item_pedido)
    pedido.calcular_preco()
    session.commit()
    return {
        "mensagem": "Item criado com sucesso",
        "Item_id": item_pedido.id,
        "preco_pedido": pedido.preco
    }

@order_router.post("pedido/remover-item/{id_tem_pedido}")
async def remover_item_pedido(id_item_pedido: int,
                               
                                session: Session = Depends(pegar_sessao), 
                                usuario: Usuario = Depends(verificar_token)):
    item_pedido = session.query(ItemPedido).filter(ItemPedido.id==id_item_pedido).first()
    pedido = session.query(Pedido).filter(Pedido.id==item_pedido.pedido).first()
    if not item_pedido:
        raise HTTPException(status_code=400, detail="Item no Pedido não existente")
    if not usuario.admin and usuario.id != item_pedido.pedido.usuario:
        raise HTTPException(status_code=401, detail="Você não pode executar essa operação")
    
    session.delete(item_pedido)
    item_pedido.pedido.calcular_preco()
    session.commit()
    return {
        "mensagem": "Item removido com sucesso",
        "preco_pedido": pedido.preco,
        "pedido": pedido
    }


#finalizar um pedido
@order_router.post("/pedido/finalizar/{id_pedido}")
async def finalizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao),usuario: Usuario = Depends(verificar_token) ):
    #usuario.admin = True
    #usuario.id = pedido.usuario
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Você não tem autorização para realizar essa ação")
    pedido.status = "FINALIZADO"
    session.commit()
    return {
        "Mensagem": f"Pedido número {pedido.id} finalizado com sucesso",
        "Pedido": pedido
    }




#visualizar 1 pedido


@order_router.get("/pedido/{id_pedido}")
async def visualizar_pedido(id_pedido:int,  session: Session = Depends(pegar_sessao),usuario: Usuario = Depends(verificar_token)):
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=403, detail="Você não tem autorização para realizar essa ação")

    return{
        "quantidade_itens_pedido": len(pedido.itens),
        "pedido": pedido
    }
#visualizar todos os pedidos de um usuário

@order_router.get("/listar/pedidos-usuarios", response_model=List[ResponsePedidoSchema])
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
        pedidos = session.query(Pedido).filter(pedidos.usuario == usuario.id).all()
        return pedidos     
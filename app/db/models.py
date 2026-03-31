from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum, Boolean
from sqlalchemy.orm import relationship
import enum
import datetime
from .database import Base

class StatusPedido(enum.Enum):
    PENDENTE = "pendente"
    PREPARANDO = "preparando"
    EM_ROTA = "em_rota"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"

class Cliente(Base):
    __tablename__ = 'clientes'
    id = Column(Integer, primary_key=True, index=True)
    whatsapp_id = Column(String(50), unique=True, index=True)
    nome = Column(String(255), nullable=True)

    pedidos = relationship("Pedido", back_populates="cliente")

class Produto(Base):
    __tablename__ = 'produtos'
    id = Column(Integer, primary_key=True, index=True)
    categoria = Column(String(100), index=True)
    nome = Column(String(255))
    preco_unitario = Column(Float)
    ativo = Column(Boolean, default=True)

class Pedido(Base):
    __tablename__ = 'pedidos'
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey('clientes.id'))
    data_hora = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(Enum(StatusPedido), default=StatusPedido.PENDENTE)

    cliente = relationship("Cliente", back_populates="pedidos")
    itens = relationship("ItemPedido", back_populates="pedido")
    entrega = relationship("Entrega", back_populates="pedido", uselist=False)
    pagamento = relationship("Pagamento", back_populates="pedido", uselist=False)

class ItemPedido(Base):
    __tablename__ = 'itens_pedido'
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey('pedidos.id'))
    produto_id = Column(Integer, ForeignKey('produtos.id'))
    quantidade = Column(Integer)
    preco_congelado = Column(Float)

    pedido = relationship("Pedido", back_populates="itens")
    produto = relationship("Produto")

class Entrega(Base):
    __tablename__ = 'entregas'
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey('pedidos.id'))
    endereco_formatado = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    distancia_km = Column(Float)
    taxa_entrega = Column(Float)

    pedido = relationship("Pedido", back_populates="entrega")

class Pagamento(Base):
    __tablename__ = 'pagamentos'
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey('pedidos.id'))
    tipo = Column(String)
    status_pagamento = Column(String, default="AGUARDANDO")

    pedido = relationship("Pedido", back_populates="pagamento")

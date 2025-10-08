from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone 
from .database import Base
import enum

class RoleEnum(enum.Enum):
    requester = "Requester"
    supervisor = "Supervisor"
    manager = "Manager"
    finance = "Finance"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    password = Column(String)
    role = Column(Enum(RoleEnum))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class BOQ(Base):
    __tablename__ = "boq"
    id = Column(Integer, primary_key=True)
    filename = Column(String)
    nama_proyek = Column(String)
    kode_proyek = Column(String)
    lokasi = Column(String)
    departemen = Column(String)
    pic = Column(String)
    no_dokumen = Column(String)
    mata_uang = Column(String)
    tanggal = Column(String)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)) 

    pbj_list = relationship("PBJ", back_populates="boq")


class PBJ(Base):
    __tablename__ = "pbj"
    id = Column(Integer, primary_key=True)
    boq_id = Column(Integer, ForeignKey("boq.id"))
    status = Column(String, default="Review")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))  
    created_by = Column(String, index=True, nullable=True)

    boq = relationship("BOQ", back_populates="pbj_list")
    items = relationship("PBJItem", back_populates="pbj")


class PBJItem(Base):
    __tablename__ = "pbj_items"
    id = Column(Integer, primary_key=True)
    pbj_id = Column(Integer, ForeignKey("pbj.id"))
    kode_item = Column(String)
    deskripsi = Column(String)
    spesifikasi = Column(String)
    kategori = Column(String)
    satuan = Column(String)
    qty = Column(Float)
    harga_satuan = Column(Float)
    total = Column(Float)
    vendor = Column(String)
    lead_time = Column(String)
    status = Column(String, default="Pending")
    keterangan = Column(String, default="-")

    pbj = relationship("PBJ", back_populates="items")
    approvals = relationship("ApprovalItem", back_populates="item", cascade="all, delete")


class ApprovalItem(Base):
    __tablename__ = "approval_items"
    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("pbj_items.id"))
    role = Column(String)
    status = Column(String)
    comment = Column(Text)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)) 
    item = relationship("PBJItem", back_populates="approvals")

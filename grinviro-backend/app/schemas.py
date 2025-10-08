# app/schemas.py
from pydantic import BaseModel, field_serializer
from typing import List, Optional
from datetime import datetime, timezone, timedelta

# ---- helper WIB ----
WIB = timezone(timedelta(hours=7))

def to_wib(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(WIB)

class WIBSchema(BaseModel):
    model_config = dict(from_attributes=True) 

    @staticmethod
    def _fmt(dt: Optional[datetime]) -> Optional[str]:
        if dt is None: 
            return None
        return to_wib(dt).strftime("%Y-%m-%d %H:%M:%S")

class UserBase(BaseModel):
    name: str
    email: str
    role: str

class UserCreate(UserBase):
    password: str

class UserOut(WIBSchema, UserBase):
    id: int
    created_at: datetime

    @field_serializer("created_at")
    def _created_at_wib(self, v: datetime, _info):
        return WIBSchema._fmt(v)

class BOQOut(WIBSchema):
    id: int
    filename: str
    nama_proyek: Optional[str]
    kode_proyek: Optional[str]
    lokasi: Optional[str]
    departemen: Optional[str]
    pic: Optional[str]
    no_dokumen: Optional[str]
    mata_uang: Optional[str]
    tanggal: Optional[str]
    created_at: datetime

    @field_serializer("created_at")
    def _created_at_wib(self, v: datetime, _info):
        return WIBSchema._fmt(v)

class ApprovalItemOut(WIBSchema):
    id: int
    role: str
    status: str
    comment: Optional[str]
    timestamp: datetime

    @field_serializer("timestamp")
    def _ts_wib(self, v: datetime, _info):
        return WIBSchema._fmt(v)

class PBJItemOut(BaseModel):
    id: int
    kode_item: Optional[str]
    deskripsi: Optional[str]
    spesifikasi: Optional[str]
    kategori: Optional[str]
    satuan: Optional[str]
    qty: Optional[float]
    harga_satuan: Optional[float]
    total: Optional[float]
    vendor: Optional[str]
    lead_time: Optional[str]
    status: Optional[str]
    keterangan: Optional[str]
    approvals: List[ApprovalItemOut] = []

    model_config = dict(from_attributes=True)

class PBJOut(WIBSchema):
    id: int
    boq: Optional[BOQOut]
    status: str
    created_at: datetime
    items: List[PBJItemOut] = []

    @field_serializer("created_at")
    def _created_at_wib(self, v: datetime, _info):
        return WIBSchema._fmt(v)

class UploadResponse(BaseModel):
    message: str
    pbj_id: int
    items_inserted: int

class ApprovalResponse(BaseModel):
    message: str
    item_status: str
    pbj_status: str

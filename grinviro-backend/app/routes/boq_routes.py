from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models, schemas
from app.auth import role_required
import openpyxl, io
from app.utils.time import fmt_wib

router = APIRouter(prefix="/boq", tags=["BOQ"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/upload", response_model=schemas.UploadResponse)
def upload_boq(file: UploadFile = File(...),
               db: Session = Depends(get_db),
               current_user: dict = Depends(role_required(["Requester"]))):
    wb = openpyxl.load_workbook(io.BytesIO(file.file.read()), data_only=True)
    ws = wb.active

    boq = models.BOQ(
        filename=file.filename,
        nama_proyek=str(ws["C3"].value or "-"),
        kode_proyek=str(ws["C4"].value or "-"),
        lokasi=str(ws["C5"].value or "-"),
        tanggal=str(ws["F3"].value or "-"),
        departemen=str(ws["F4"].value or "-"),
        pic=str(ws["F5"].value or "-"),
        no_dokumen=str(ws["J3"].value or "-"),
        mata_uang=str(ws["J5"].value or "-")
    )
    db.add(boq)
    db.commit()
    db.refresh(boq)

    requester_email = current_user["sub"]  
    pbj = models.PBJ(boq_id=boq.id, status="Review", created_by=requester_email)
    db.add(pbj)
    db.commit()
    db.refresh(pbj)

    start_row = 8
    inserted = 0
    for row in ws.iter_rows(min_row=start_row, values_only=True):
        if not any(row): continue
        try:
            item = models.PBJItem(
                pbj_id=pbj.id,
                kode_item=str(row[1] or "-"),
                deskripsi=str(row[2] or "-"),
                spesifikasi=str(row[3] or "-"),
                kategori=str(row[4] or "-"),
                satuan=str(row[5] or "-"),
                qty=float(row[6] or 0),
                harga_satuan=float(str(row[7]).replace(",", "") or 0),
                total=float(str(row[8]).replace(",", "") or 0),
                vendor=str(row[9] or "-"),
                lead_time=str(row[10] or "-"),
                status="Pending"
            )
            db.add(item)
            inserted += 1
        except Exception as e:
            print("Skip:", e)
    db.commit()
    return schemas.UploadResponse(message="✅ BOQ uploaded & PBJ generated", pbj_id=pbj.id, items_inserted=inserted)

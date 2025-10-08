from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import SessionLocal
from app import models
from app.auth import role_required
from app.utils.time import fmt_wib  # ✅ untuk format WIB

router = APIRouter(prefix="/approval/item", tags=["Item Approval"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _is_approved_by(db: Session, item_id: int, role: str) -> bool:
    return db.query(models.ApprovalItem).filter(
        models.ApprovalItem.item_id == item_id,
        models.ApprovalItem.role == role,
        models.ApprovalItem.status == "Approved",
    ).count() > 0


@router.patch("/{item_id}")
def approve_or_reject_item(
    item_id: int,
    payload: dict,  # body: { "status": "Approved" | "Rejected", "comment": "..." }
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required(["Supervisor", "Manager", "Finance"]))
):
    role = current_user["role"]
    status = payload.get("status")
    comment = payload.get("comment", "-")

    if status not in ["Approved", "Rejected"]:
        raise HTTPException(status_code=400, detail="Status harus 'Approved' atau 'Rejected'")

    # Ambil item
    item = db.query(models.PBJItem).filter(models.PBJItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item PBJ tidak ditemukan")

    # ✅ Validasi berjenjang pakai riwayat approval
    if role == "Manager":
        if not _is_approved_by(db, item.id, "Supervisor"):
            raise HTTPException(status_code=400, detail="Belum di-approve oleh Supervisor")
    elif role == "Finance":
        if not _is_approved_by(db, item.id, "Manager"):
            raise HTTPException(status_code=400, detail="Belum di-approve oleh Manager")
    # Supervisor tidak perlu prasyarat; boleh approve dari Pending/Rejected

    # Simpan log approval
    now_utc = datetime.utcnow()
    approval_log = models.ApprovalItem(
        item_id=item.id,
        role=role,
        status=status,
        comment=comment,
        timestamp=now_utc,  # disimpan UTC
    )
    db.add(approval_log)

    # Update status/keterangan terakhir di item (tetap ringkas)
    item.status = status
    item.keterangan = comment
    db.commit()
    db.refresh(item)

    # Jika ditolak, tandai PBJ menjadi "Rejected"
    if status == "Rejected":
        pbj = db.query(models.PBJ).filter(models.PBJ.id == item.pbj_id).first()
        if pbj:
            pbj.status = "Rejected"
            db.commit()

    # (Opsional) jika semua item Approved, set PBJ Approved
    pbj = db.query(models.PBJ).filter(models.PBJ.id == item.pbj_id).first()
    if pbj:
        all_items = db.query(models.PBJItem).filter(models.PBJItem.pbj_id == pbj.id).all()
        if all_items and all(i.status == "Approved" for i in all_items):
            pbj.status = "Approved"
            db.commit()

    # ✅ Tampilkan timestamp dalam WIB di response
    return {
        "message": f"✅ Item '{item.deskripsi}' berhasil {status.lower()} oleh {role}",
        "item_id": item.id,
        "status": item.status,
        "role": role,
        "comment": comment,
        "timestamp_wib": fmt_wib(now_utc),  # ← format WIB untuk ditampilkan
    }

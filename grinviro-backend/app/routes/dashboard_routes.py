# app/routes/dashboard_routes.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, exists, func
from sqlalchemy.orm import Session
from collections import defaultdict
from app.utils.time import fmt_wib


from app.database import SessionLocal
from app import models
from app.auth import role_required

router = APIRouter(prefix="/dashboard", tags=["Dashboard Item Tracking"])

# ---------- DB Session ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
def get_final_status(approvals):
    roles = ("Supervisor", "Manager", "Finance")
    statuses = {a.role: a.status for a in approvals}
    if any(s == "Rejected" for s in statuses.values()):
        return "Rejected"
    elif all(statuses.get(r) == "Approved" for r in roles):
        return "Approved"
    else:
        return "Pending"


@router.get("/")
def get_items_tracking(
    pbj_id: int | None = Query(None, description="Filter berdasarkan ID PBJ (opsional)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required(["Requester", "Supervisor", "Manager", "Finance"])),
):
    role = current_user["role"]
    user_email = current_user["sub"]

    q = (
        db.query(models.PBJItem, models.PBJ, models.BOQ)
        .join(models.PBJ, models.PBJItem.pbj_id == models.PBJ.id)
        .join(models.BOQ, models.PBJ.boq_id == models.BOQ.id)
        .order_by(models.PBJItem.id.asc())
    )

    if pbj_id:
        q = q.filter(models.PBJItem.pbj_id == pbj_id)

    if role == "Requester":
        q = q.filter(models.PBJ.created_by == user_email)

    if role == "Supervisor":
        q = q.filter(
            ~exists().where(
                and_(
                    models.ApprovalItem.item_id == models.PBJItem.id,
                    models.ApprovalItem.role == "Supervisor",
                    models.ApprovalItem.status.in_(["Approved", "Rejected"]),
                )
            )
        )

    if role == "Manager":
        q = q.filter(
            exists().where(
                and_(
                    models.ApprovalItem.item_id == models.PBJItem.id,
                    models.ApprovalItem.role == "Supervisor",
                    models.ApprovalItem.status == "Approved",
                )
            )
        ).filter(
            ~exists().where(
                and_(
                    models.ApprovalItem.item_id == models.PBJItem.id,
                    models.ApprovalItem.role == "Manager",
                    models.ApprovalItem.status.in_(["Approved", "Rejected"]),
                )
            )
        )

    if role == "Finance":
        q = q.filter(
            exists().where(
                and_(
                    models.ApprovalItem.item_id == models.PBJItem.id,
                    models.ApprovalItem.role == "Manager",
                    models.ApprovalItem.status == "Approved",
                )
            )
        ).filter(
            ~exists().where(
                and_(
                    models.ApprovalItem.item_id == models.PBJItem.id,
                    models.ApprovalItem.role == "Finance",
                    models.ApprovalItem.status.in_(["Approved", "Rejected"]),
                )
            )
        )

    rows = q.all()
    if not rows:
        return {
            "role": role,
            "filtered_by_pbj": pbj_id if pbj_id else "All",
            "total_items": 0,
            "data": [],
        }

    item_ids = [item.id for (item, _pbj, _boq) in rows]
    approvals_all = (
        db.query(models.ApprovalItem)
        .filter(models.ApprovalItem.item_id.in_(item_ids))
        .order_by(models.ApprovalItem.timestamp.asc())
        .all()
    )

    approvals_by_item: dict[int, list[models.ApprovalItem]] = defaultdict(list)
    for a in approvals_all:
        approvals_by_item[a.item_id].append(a)

    data = []
    for item, pbj, boq in rows:
        approvals = approvals_by_item.get(item.id, [])
        progress = {"Supervisor": "-", "Manager": "-", "Finance": "-"}
        for a in approvals:
            progress[a.role] = a.status

        approval_history = [
            {
                "role": a.role,
                "status": a.status,
                "comment": a.comment,
                "timestamp": fmt_wib(a.timestamp),
            }
            for a in approvals
        ]

        final_status = get_final_status(approvals)

        data.append(
            {
                "id": item.id,
                "pbj_id": pbj.id,
                "nama_pbj": f"PBJ-{pbj.id}",
                "nama_proyek": (boq.nama_proyek or "-") if boq else "-",
                "kode_item": item.kode_item,
                "deskripsi": item.deskripsi,
                "kategori": item.kategori,
                "qty": item.qty,
                "satuan": item.satuan,
                "harga_satuan": item.harga_satuan,
                "total": item.total,
                "vendor": item.vendor,
                "lead_time": item.lead_time,
                "status": final_status,
                "approval_progress": progress,
                "approval_history": approval_history,
            }
        )

    return {
        "role": role,
        "filtered_by_pbj": pbj_id if pbj_id else "All",
        "total_items": len(data),
        "data": data,
    }
# ============================================================
# PATCH /dashboard/item/revise/{item_id}
# ============================================================
@router.patch("/item/revise/{item_id}")
def revise_rejected_item(
    item_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required(["Requester"])),
):
    requester_email = current_user["sub"]
    role = current_user["role"]

    item = db.query(models.PBJItem).filter(models.PBJItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if item.status != "Rejected":
        raise HTTPException(status_code=400, detail="Item is not in Rejected status")

    # Update field yang dikirim
    for field in ["deskripsi", "spesifikasi", "qty", "harga_satuan", "vendor", "lead_time"]:
        if field in payload:
            setattr(item, field, payload[field])

    # Reset status dan catatan
    item.status = "Pending"
    item.keterangan = "Revised by Requester"

    # Hapus approval lama (start ulang alur approval)
    db.query(models.ApprovalItem).filter(models.ApprovalItem.item_id == item.id).delete()

    # Log revisi
    db.add(
        models.ApprovalItem(
            item_id=item.id,
            role=role,
            status="Revised",
            comment=f"Requester {requester_email} revised item after rejection.",
        )
    )

    db.commit()
    db.refresh(item)

    return {
        "message": "✅ Item revised successfully and sent for re-approval",
        "item_id": item.id,
        "status": item.status,
        "updated_fields": payload,
    }
    
@router.get("/pbj-options")
def get_pbj_options(
    db: Session = Depends(get_db),
    q: str | None = Query(None, description="Cari nama/kode proyek (opsional)"),
    current_user: dict = Depends(role_required(["Requester", "Supervisor", "Manager", "Finance"])),
):
    role = current_user["role"]
    user_email = current_user["sub"]

    # Base: PBJ join BOQ (untuk ambil nama/kode proyek)
    base = (
        db.query(models.PBJ, models.BOQ)
        .join(models.BOQ, models.PBJ.boq_id == models.BOQ.id)
        .order_by(models.PBJ.created_at.desc())
    )

    # Filter pencarian teks (opsional)
    if q:
        like = f"%{q}%"
        base = base.filter(
            (models.BOQ.nama_proyek.ilike(like)) |
            (models.BOQ.kode_proyek.ilike(like))
        )

    # Role gating di level PBJ (menggunakan exists di item)
    if role == "Requester":
        base = base.filter(models.PBJ.created_by == user_email)

    elif role == "Supervisor":
        # minimal ada item yang BELUM diputus oleh Supervisor
        base = base.filter(
            exists().where(
                (models.PBJItem.pbj_id == models.PBJ.id) &
                ~exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Supervisor") &
                    (models.ApprovalItem.status.in_(["Approved", "Rejected"]))
                )
            )
        )

    elif role == "Manager":
        # minimal ada item yang sudah Approved Supervisor namun BELUM diputus Manager
        base = base.filter(
            exists().where(
                (models.PBJItem.pbj_id == models.PBJ.id) &
                exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Supervisor") &
                    (models.ApprovalItem.status == "Approved")
                ) &
                ~exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Manager") &
                    (models.ApprovalItem.status.in_(["Approved", "Rejected"]))
                )
            )
        )

    elif role == "Finance":
        # minimal ada item yang sudah Approved Manager namun BELUM diputus Finance
        base = base.filter(
            exists().where(
                (models.PBJItem.pbj_id == models.PBJ.id) &
                exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Manager") &
                    (models.ApprovalItem.status == "Approved")
                ) &
                ~exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Finance") &
                    (models.ApprovalItem.status.in_(["Approved", "Rejected"]))
                )
            )
        )

    rows = base.all()
    if not rows:
        return {"role": role, "total_pbj": 0, "options": []}

    # Hitung total item & pending-per-role per PBJ (ringkas & cukup cepat untuk dropdown)
    options = []
    for pbj, boq in rows:
        total_items = db.query(func.count(models.PBJItem.id)).filter(models.PBJItem.pbj_id == pbj.id).scalar()

        # pending untuk role saat ini (supaya dropdown bisa nunjukin angka “butuh aksi”)
        if role == "Supervisor":
            pending = db.query(func.count(models.PBJItem.id)).filter(
                models.PBJItem.pbj_id == pbj.id,
                ~exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Supervisor") &
                    (models.ApprovalItem.status.in_(["Approved", "Rejected"]))
                )
            ).scalar()
        elif role == "Manager":
            pending = db.query(func.count(models.PBJItem.id)).filter(
                models.PBJItem.pbj_id == pbj.id,
                exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Supervisor") &
                    (models.ApprovalItem.status == "Approved")
                ),
                ~exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Manager") &
                    (models.ApprovalItem.status.in_(["Approved", "Rejected"]))
                )
            ).scalar()
        elif role == "Finance":
            pending = db.query(func.count(models.PBJItem.id)).filter(
                models.PBJItem.pbj_id == pbj.id,
                exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Manager") &
                    (models.ApprovalItem.status == "Approved")
                ),
                ~exists().where(
                    (models.ApprovalItem.item_id == models.PBJItem.id) &
                    (models.ApprovalItem.role == "Finance") &
                    (models.ApprovalItem.status.in_(["Approved", "Rejected"]))
                )
            ).scalar()
        else:
            # Requester: pending tidak relevan; tampilkan 0
            pending = 0

        label = (
            (boq.kode_proyek or "").strip() or f"PBJ-{pbj.id}"
        )
        subtitle = (boq.nama_proyek or "-")

        options.append({
            "pbj_id": pbj.id,
            "label": label,                    # cocok dipakai sebagai text dropdown
            "subtitle": subtitle,              # bisa ditampilkan kecil di bawah label (opsional)
            "total_items": total_items,
            "pending_for_role": int(pending),
        })

    return {"role": role, "total_pbj": len(options), "options": options}

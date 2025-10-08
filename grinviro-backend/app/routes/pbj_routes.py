from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import and_, exists
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app import models
from app.auth import role_required
import openpyxl
from openpyxl.styles import Alignment, PatternFill, Border, Side
from openpyxl.cell.cell import MergedCell
from datetime import timezone, timedelta
import os, tempfile

router = APIRouter(prefix="/pbj", tags=["PBJ Export"])
WIB = timezone(timedelta(hours=7))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def fmt_wib(dt):
    if not dt:
        return "-"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(WIB).strftime("%Y-%m-%d %H:%M:%S")

def autosize_columns_safe(ws):
    for col_cells in ws.columns:
        first_real_cell = next((c for c in col_cells if not isinstance(c, MergedCell)), None)
        if not first_real_cell:
            continue
        col_letter = first_real_cell.column_letter
        max_length = 0
        for cell in col_cells:
            try:
                if cell.value is not None:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2

def unmerge_in_area(ws, start_row, max_rows, max_col=9):
    end_row = start_row + max_rows
    to_unmerge = []
    for mr in list(ws.merged_cells.ranges):
        min_col, min_row, max_col_r, max_row_r = mr.min_col, mr.min_row, mr.max_col, mr.max_row
        overlap_col = not (max_col_r < 1 or min_col > max_col)
        overlap_row = not (max_row_r < start_row or min_row > end_row)
        if overlap_col and overlap_row:
            to_unmerge.append(mr)
    for mr in to_unmerge:
        ws.unmerge_cells(str(mr))

def clear_item_area(ws, start_row, max_rows, max_col=9):
    for r in range(start_row, start_row + max_rows):
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            if not isinstance(cell, MergedCell):
                cell.value = None

def fill_header(ws, pbj_obj, boq):
    ws["C3"].value = f"PBJ-{pbj_obj.id:05d}"
    ws["C4"].value = (boq.tanggal if boq else "-") or "-"
    ws["C5"].value = (boq.departemen if boq else "-") or "-"

def safe_sheet_title(pbj, boq):
    raw = (boq.kode_proyek if (boq and boq.kode_proyek) else f"PBJ-{pbj.id}") or f"PBJ-{pbj.id}"
    bad = '[]:*?/\\'
    safe = "".join("_" if ch in bad else ch for ch in raw)
    return (safe[:31]) or f"PBJ-{pbj.id}"

def build_approval_map(db, item_ids):
    if not item_ids:
        return {}
    logs = (
        db.query(models.ApprovalItem)
        .filter(models.ApprovalItem.item_id.in_(item_ids))
        .order_by(models.ApprovalItem.timestamp.asc())
        .all()
    )
    out = {}
    for a in logs:
        d = out.setdefault(a.item_id, {})
        d[a.role] = {
            "status": a.status or "-",
            "comment": a.comment or "-",
            "timestamp": fmt_wib(a.timestamp),
            "by": getattr(a, "acted_by", None) or "-",
        }
    return out

def summarize_approvals(appr):
    roles = ("Supervisor", "Manager", "Finance")
    parts = []
    for role in roles:
        info = appr.get(role)
        if not info:
            continue
        by = f" by {info['by']}" if info["by"] != "-" else ""
        ts = f" ({info['timestamp']})" if info["timestamp"] != "-" else ""
        cm = f" - {info['comment']}" if info["comment"] != "-" else ""
        parts.append(f"- {role}: {info['status']}{by}{ts}{cm}")
    if not parts:
        return "-"
    return "\n".join(parts)

def get_final_status(appr):
    roles = ("Supervisor", "Manager", "Finance")
    statuses = [appr.get(r, {}).get("status", "-") for r in roles]
    if all(s == "Approved" for s in statuses if s != "-") and len([s for s in statuses if s != "-"]) == len(roles):
        return "Approved"
    elif any(s == "Rejected" for s in statuses):
        return "Rejected"
    else:
        return "Pending"

def write_items_to_ws(ws, items, appr_map, start_row=8):
    fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
    border = Border(left=Side(style="thin"), right=Side(style="thin"), top=Side(style="thin"), bottom=Side(style="thin"))
    align_c = Alignment(horizontal="center", vertical="center")
    align_l = Alignment(horizontal="left", vertical="center", wrap_text=True)
    for idx, it in enumerate(items, start=1):
        r = start_row + idx - 1
        info = appr_map.get(it.id, {})
        summary = summarize_approvals(info)
        status_final = get_final_status(info)
        ws[f"A{r}"] = idx
        ws[f"B{r}"] = it.deskripsi or "-"
        ws[f"C{r}"] = it.spesifikasi or "-"
        ws[f"D{r}"] = int(it.qty) if it.qty else 0
        ws[f"E{r}"] = it.satuan or "-"
        ws[f"F{r}"] = float(it.harga_satuan) if it.harga_satuan else 0
        ws[f"G{r}"] = int(it.lead_time) if str(it.lead_time).isdigit() else (it.lead_time or "-")
        ws[f"H{r}"] = summary
        ws[f"I{r}"] = status_final
        for c in range(1, 10):
            cell = ws.cell(row=r, column=c)
            cell.fill = fill
            cell.border = border
            cell.alignment = align_c if c in (1, 4, 6, 7) else align_l
            if c in (4, 6):
                cell.number_format = "#,##0"

def build_dashboard_like_query(db, role, user_email, pbj_id):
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
            ~exists().where(and_(
                models.ApprovalItem.item_id == models.PBJItem.id,
                models.ApprovalItem.role == "Supervisor",
                models.ApprovalItem.status.in_(["Approved", "Rejected"]),
            ))
        )
    if role == "Manager":
        q = q.filter(
            exists().where(and_(
                models.ApprovalItem.item_id == models.PBJItem.id,
                models.ApprovalItem.role == "Supervisor",
                models.ApprovalItem.status == "Approved",
            ))
        ).filter(
            ~exists().where(and_(
                models.ApprovalItem.item_id == models.PBJItem.id,
                models.ApprovalItem.role == "Manager",
                models.ApprovalItem.status.in_(["Approved", "Rejected"]),
            ))
        )
    if role == "Finance":
        q = q.filter(
            exists().where(and_(
                models.ApprovalItem.item_id == models.PBJItem.id,
                models.ApprovalItem.role == "Manager",
                models.ApprovalItem.status == "Approved",
            ))
        ).filter(
            ~exists().where(and_(
                models.ApprovalItem.item_id == models.PBJItem.id,
                models.ApprovalItem.role == "Finance",
                models.ApprovalItem.status.in_(["Approved", "Rejected"]),
            ))
        )
    return q

@router.get("/export-all")
def export_all_pbj(
    pbj_id: int | None = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required(["Requester", "Supervisor", "Manager", "Finance"])),
):
    role = current_user["role"]
    user_email = current_user["sub"]
    q = build_dashboard_like_query(db, role, user_email, pbj_id)
    rows = q.all()
    if not rows:
        raise HTTPException(status_code=404, detail="Tidak ada data")
    by_pbj, item_ids = {}, []
    for item, pbj_obj, boq in rows:
        item_ids.append(item.id)
        by_pbj.setdefault(pbj_obj.id, {"pbj": pbj_obj, "boq": boq, "items": []})["items"].append(item)
    appr_map = build_approval_map(db, item_ids)
    template = os.path.join(os.getcwd(), "Template_PBJ.xlsx")
    if not os.path.exists(template):
        raise HTTPException(status_code=404, detail="Template not found")
    wb = openpyxl.load_workbook(template)
    base_ws = wb.active
    base_ws.title = "TEMPLATE"
    for _, bundle in by_pbj.items():
        pbj, boq, items = bundle["pbj"], bundle["boq"], bundle["items"]
        ws = wb.copy_worksheet(base_ws)
        ws.title = safe_sheet_title(pbj, boq)
        fill_header(ws, pbj, boq)
        start_row = 8
        max_rows = max(200, len(items) + 50)
        unmerge_in_area(ws, start_row, max_rows)
        clear_item_area(ws, start_row, max_rows)
        write_items_to_ws(ws, items, appr_map, start_row)
        autosize_columns_safe(ws)
    wb.remove(base_ws)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
    wb.save(tmp.name)
    wb.close()
    suffix = f"_PBJ-{pbj_id}" if pbj_id else ""
    return FileResponse(tmp.name, filename=f"Rekap_PBJ{suffix}.xlsx")

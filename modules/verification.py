from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from modules.auth import role_required, current_username
from modules.portfolio import read_json, write_json
verification_bp=Blueprint("verification",__name__)
@verification_bp.route("/verification")
@role_required("curator","admin")
def queue():
 p=[dict(x,kind="project") for x in read_json("projects.json") if x.get("status")=="На проверке"]; c=[dict(x,kind="certificate") for x in read_json("certificates.json") if x.get("status")=="На проверке"]; return render_template("verification.html",pending=p+c)
@verification_bp.route("/verification/<kind>/<int:item_id>",methods=["POST"])
@role_required("curator","admin")
def decide(kind,item_id):
 if kind not in ("project","certificate"): return redirect(url_for("verification.queue"))
 fn="projects.json" if kind=="project" else "certificates.json"; items=read_json(fn); item=next((x for x in items if x.get("id")==item_id),None)
 if not item: flash("Материал не найден.","error"); return redirect(url_for("verification.queue"))
 decision=request.form.get("decision")
 if decision not in ("Подтверждён","Отклонён"): return redirect(url_for("verification.queue"))
 item.update(status=decision,reviewed_at=datetime.now().isoformat(timespec="seconds"),reviewed_by=current_username(),comment=request.form.get("comment","").strip()[:1000]); write_json(fn,items); flash("Результат проверки сохранён.","success"); return redirect(url_for("verification.queue"))

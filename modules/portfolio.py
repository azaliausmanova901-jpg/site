import json, os
from pathlib import Path
from uuid import uuid4
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from modules.auth import role_required, current_username
portfolio_bp=Blueprint("portfolio",__name__)
ROOT=Path(__file__).resolve().parent.parent; DATA_DIR=ROOT/"data"; UPLOAD_DIR=ROOT/"uploads"
ALLOWED={"pdf","png","jpg","jpeg","webp"}
def read_json(name):
 p=DATA_DIR/name
 if not p.exists(): return []
 try:
  with p.open(encoding="utf-8") as f: v=json.load(f)
  return v if isinstance(v,list) else []
 except (ValueError,OSError): return []
def write_json(name,data):
 DATA_DIR.mkdir(exist_ok=True); p=DATA_DIR/name; tmp=p.with_suffix(p.suffix+".tmp")
 with tmp.open("w",encoding="utf-8") as f: json.dump(data,f,ensure_ascii=False,indent=2); f.flush(); os.fsync(f.fileno())
 os.replace(tmp,p)
def save_file(file,folder):
 if not file or not file.filename: return ""
 safe=secure_filename(file.filename)
 if "." not in safe or safe.rsplit(".",1)[1].lower() not in ALLOWED: raise ValueError("Допустимы PDF, PNG, JPG, JPEG и WEBP.")
 ext=safe.rsplit(".",1)[1].lower(); name=uuid4().hex+"."+ext; dest=UPLOAD_DIR/folder; dest.mkdir(parents=True,exist_ok=True); file.save(dest/name)
 return f"{folder}/{name}"
@portfolio_bp.route("/portfolio")
@role_required("student")
def index():
 u=current_username(); return render_template("portfolio.html",projects=[x for x in read_json("projects.json") if x.get("username")==u],certificates=[x for x in read_json("certificates.json") if x.get("username")==u])
@portfolio_bp.route("/portfolio/add/<kind>",methods=["POST"])
@role_required("student")
def add(kind):
 if kind not in ("project","certificate"): return redirect(url_for("portfolio.index"))
 project=kind=="project"; fname="projects.json" if project else "certificates.json"; folder="projects" if project else "certificates"
 title=request.form.get("title","").strip()
 if not title: flash("Укажите название.","error"); return redirect(url_for("portfolio.index"))
 try: uploaded=save_file(request.files.get("file"),folder)
 except ValueError as e: flash(str(e),"error"); return redirect(url_for("portfolio.index"))
 items=read_json(fname); item={"id":max([x.get("id",0) for x in items] or [0])+1,"username":current_username(),"title":title[:200],"description":request.form.get("description","").strip()[:3000],"file":uploaded,"status":"На проверке","created_at":datetime.now().date().isoformat()}
 if project: item.update(category=request.form.get("category","Учебный проект")[:100],technologies=request.form.get("technologies","")[:500],link=request.form.get("link","")[:500])
 else: item.update(organization=request.form.get("organization","")[:200],date=request.form.get("date","")[:20])
 items.append(item); write_json(fname,items); flash("Материал добавлен и отправлен на проверку.","success"); return redirect(url_for("portfolio.index"))

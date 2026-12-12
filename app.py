import os
from functools import wraps
from flask import Flask,render_template,request,redirect,url_for,session,flash,send_from_directory,abort
from werkzeug.security import generate_password_hash,check_password_hash
from modules.portfolio import portfolio_bp,UPLOAD_DIR
from modules.verification import verification_bp
app=Flask(__name__); app.secret_key=os.environ.get("SECRET_KEY","dev-key-change-before-deployment"); app.config["MAX_CONTENT_LENGTH"]=10*1024*1024
USERS={
"student":{"password_hash":generate_password_hash("Student123!"),"role":"student","role_name":"Студент","profile":{"full_name":"Иванов Иван Иванович","group":"1042/9","specialty":"09.02.07 Информационные системы и программирование","email":"ivanov.student@example.com","phone":"+7 (900) 111-22-33"}},
"curator":{"password_hash":generate_password_hash("Curator123!"),"role":"curator","role_name":"Куратор","profile":{"full_name":"Петрова Анна Сергеевна","group":"1042/9","specialty":"Куратор учебной группы","email":"petrova.curator@example.com","phone":"+7 (900) 222-33-44"}},
"admin":{"password_hash":generate_password_hash("Admin123!"),"role":"admin","role_name":"Администратор","profile":{"full_name":"Сидоров Алексей Викторович","group":"Администрация","specialty":"Администрирование информационной системы","email":"admin@example.com","phone":"+7 (900) 333-44-55"}}}
app.register_blueprint(portfolio_bp); app.register_blueprint(verification_bp)
def login_required(fn):
 @wraps(fn)
 def wrap(*a,**kw):
  if "username" not in session:return redirect(url_for("login"))
  return fn(*a,**kw)
 return wrap
@app.route("/",methods=["GET","POST"])
def login():
 if "username" in session:return redirect(url_for("profile"))
 if request.method=="POST":
  name=request.form.get("username","").strip(); user=USERS.get(name)
  if user and check_password_hash(user["password_hash"],request.form.get("password","")):
   session.clear();session["username"]=name;session["role"]=user["role"];return redirect(url_for("profile"))
  flash("Неверный логин или пароль. Проверьте данные и попробуйте ещё раз.","error")
 return render_template("login.html")
@app.route("/profile")
@login_required
def profile():
 u=USERS[session["username"]];return render_template("profile.html",profile=u["profile"],role_name=u["role_name"],username=session["username"],role=u["role"])
@app.route("/uploads/<path:filename>")
@login_required
def uploaded_file(filename):
 path=(UPLOAD_DIR/filename).resolve()
 if not str(path).startswith(str(UPLOAD_DIR.resolve())) or not path.is_file():abort(404)
 return send_from_directory(UPLOAD_DIR,filename)
@app.route("/logout",methods=["POST"])
@login_required
def logout():
 session.clear();flash("Вы вышли из системы.","success");return redirect(url_for("login"))
@app.errorhandler(413)
def too_large(e):
 flash("Файл слишком большой. Максимум — 10 МБ.","error");return redirect(request.referrer or url_for("login"))
if __name__=="__main__":app.run(debug=False)

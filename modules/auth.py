from functools import wraps
from flask import session, redirect, url_for, flash
def current_username(): return session.get("username")
def current_role(): return session.get("role")
def role_required(*roles):
 def deco(view):
  @wraps(view)
  def wrapped(*a,**kw):
   if not current_username(): return redirect(url_for("login"))
   if current_role() not in roles:
    flash("Недостаточно прав.","error"); return redirect(url_for("profile"))
   return view(*a,**kw)
  return wrapped
 return deco

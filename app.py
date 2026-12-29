import os, io, json, math
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from database import connect, init_db
from ai_service import generate

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")
init_db()

def login_required(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        if "uid" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return inner

def get_project(pid):
    with connect() as db:
        p = db.execute("SELECT * FROM projects WHERE id=? AND user_id=?", (pid, session["uid"])).fetchone()
    if not p: abort(404)
    return p

@app.route("/")
def home():
    return redirect(url_for("dashboard")) if session.get("uid") else render_template("home.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name=request.form.get("username","").strip(); email=request.form.get("email","").strip().lower(); pw=request.form.get("password","")
        if not name or not email or len(pw)<8:
            flash("Enter all details. Password must be at least 8 characters."); return render_template("register.html")
        try:
            with connect() as db:
                cur=db.execute("INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",(name,email,generate_password_hash(pw)))
                session["uid"]=cur.lastrowid; session["username"]=name
            return redirect(url_for("dashboard"))
        except Exception:
            flash("Email already registered or invalid. Please try logging in.")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        with connect() as db:
            u=db.execute("SELECT * FROM users WHERE email=?",(request.form.get("email","").lower().strip(),)).fetchone()
        if u and check_password_hash(u["password_hash"],request.form.get("password","")):
            session["uid"]=u["id"]; session["username"]=u["username"]
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    with connect() as db:
        projects=db.execute("SELECT * FROM projects WHERE user_id=? ORDER BY id DESC",(session["uid"],)).fetchall()
    return render_template("dashboard.html",projects=projects)

@app.route("/projects/new",methods=["GET","POST"])
@login_required
def new_project():
    if request.method=="POST":
        title=request.form.get("title","").strip(); idea=request.form.get("idea","").strip(); domain=request.form.get("domain","General")
        if not title or not idea:
            flash("Project title and idea are required."); return render_template("new_project.html")
        data,source=generate(title,idea,domain)
        with connect() as db:
            cur=db.execute("INSERT INTO projects(user_id,title,domain,problem,summary) VALUES(?,?,?,?,?)",(session["uid"],title,domain,data.get("problem",idea),data.get("summary","")))
            pid=cur.lastrowid; ids={}
            for i,c in enumerate(data.get("components",[])):
                cc=db.execute("INSERT INTO components(project_id,name,category,description,x,y) VALUES(?,?,?,?,?,?)",(pid,c.get("name",f"Part {i+1}"),c.get("category","General"),c.get("description",""),(i%3)*2.0,(i//3)*1.6))
                valid=[]
                for g in (c.get("geometry") or [])[:20] if isinstance(c.get("geometry"),list) else []:
                    if not isinstance(g,dict) or g.get("shape") not in ("box","cylinder","sphere","cone"):
                        continue
                    try:
                        pos=[float(v) for v in g["position"]]
                        size=[float(v) for v in g["size"]]
                        rot=[float(v) for v in g.get("rotation",[0,0,0])]
                        if all(len(v)==3 for v in (pos,size,rot)) and min(size)>0 and all(math.isfinite(v) and abs(v)<=1000 for v in pos+size+rot):
                            valid.append(dict(shape=g["shape"],position=pos,size=size,rotation=rot))
                    except (KeyError,TypeError,ValueError,OverflowError):
                        continue
                if valid:
                    db.execute("INSERT INTO component_geometry(component_id,primitives) VALUES(?,?)",(cc.lastrowid,json.dumps(valid)))
                ids[c.get("name")]=cc.lastrowid
            for rel in data.get("relationships",[]):
                a=ids.get(rel.get("source")); b=ids.get(rel.get("target"))
                if a and b and a!=b:
                    db.execute("INSERT INTO relationships(project_id,source_id,target_id,relation) VALUES(?,?,?,?)",(pid,a,b,rel.get("type","connects to")))
            for kind,label,text in [("architecture","System architecture",data.get("architecture","")),("documentation","Technical documentation",data.get("documentation","")),("solution","Proposed solution",data.get("solution",""))]:
                db.execute("INSERT INTO artifacts(project_id,kind,title,content) VALUES(?,?,?,?)",(pid,kind,label,text))
        flash(source)
        return redirect(url_for("project",pid=pid))
    return render_template("new_project.html")

@app.route("/projects/<int:pid>")
@login_required
def project(pid):
    p=get_project(pid)
    with connect() as db:
        parts=db.execute("SELECT * FROM components WHERE project_id=?",(pid,)).fetchall()
        geometry={row["component_id"]:json.loads(row["primitives"]) for row in db.execute(
            "SELECT g.* FROM component_geometry g JOIN components c ON c.id=g.component_id WHERE c.project_id=?",(pid,))}
        parts=[dict(c,geometry=geometry.get(c["id"],[])) for c in parts]
        rels=db.execute("SELECT r.*,a.name AS source,b.name AS target FROM relationships r JOIN components a ON a.id=r.source_id JOIN components b ON b.id=r.target_id WHERE r.project_id=?",(pid,)).fetchall()
        arts=db.execute("SELECT * FROM artifacts WHERE project_id=?",(pid,)).fetchall()
    scene_data = {
        "parts": [dict(c) for c in parts],
        "relationships": [dict(r) for r in rels],
    }
    return render_template("project.html",p=p,parts=parts,rels=rels,arts=arts,scene_data=scene_data)

@app.route("/projects/<int:pid>/export")
@login_required
def export(pid):
    p=get_project(pid)
    with connect() as db:
        parts=db.execute("SELECT * FROM components WHERE project_id=?",(pid,)).fetchall()
        rels=db.execute("SELECT r.relation,a.name AS source,b.name AS target FROM relationships r JOIN components a ON a.id=r.source_id JOIN components b ON b.id=r.target_id WHERE r.project_id=?",(pid,)).fetchall()
        arts=db.execute("SELECT * FROM artifacts WHERE project_id=?",(pid,)).fetchall()
    lines=[f"# {p['title']}","",f"Domain: {p['domain']}","","## Problem",p["problem"],"","## Summary",p["summary"],"","## Components"]
    lines += [f"- **{c['name']}** ({c['category']}): {c['description']}" for c in parts]
    lines += ["","## Relationships"]+[f"- {r['source']} — {r['relation']} — {r['target']}" for r in rels]
    for a in arts: lines += ["",f"## {a['title']}",a["content"]]
    return send_file(io.BytesIO("\n".join(lines).encode()),as_attachment=True,download_name=f"protoforge_project_{pid}.md",mimetype="text/markdown")

@app.route("/projects/<int:pid>/delete",methods=["POST"])
@login_required
def delete(pid):
    get_project(pid)
    with connect() as db: db.execute("DELETE FROM projects WHERE id=?",(pid,))
    flash("Project deleted.")
    return redirect(url_for("dashboard"))

@app.route("/health")
def health(): return {"status":"ok","database":"sqlite"}

if __name__=="__main__":
    app.run(debug=True)

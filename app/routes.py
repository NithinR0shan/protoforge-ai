from io import BytesIO
import json
import math
from flask import Blueprint, jsonify, render_template, request, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from . import db
from .models import Project, Component, FailurePrediction, Connection, ComponentGeometry
from .services import build_project, enrich_with_llm, failure_analysis

bp = Blueprint('main', __name__)

@bp.get('/')
def index():
    projects = Project.query.order_by(Project.id.desc()).limit(12).all()
    return render_template('index.html', projects=projects)

@bp.post('/api/projects')
def create_project():
    payload = request.get_json(silent=True) or {}
    idea = (payload.get('idea') or '').strip()
    if len(idea) < 8:
        return jsonify(error='Please enter a project idea of at least 8 characters.'), 400
    data, mode = enrich_with_llm(build_project(idea))
    project = Project(title=data['title'][:180], idea=idea, domain=data.get('domain','mixed'), description=data['description'])
    db.session.add(project)
    for item in data['components']:
        db.session.add(Component(project=project, code=item['code'], name=item['name'], material=item.get('material','Not specified'),
          function=item.get('function',''), category=item.get('category','general'), x=float(item.get('x',0)), y=float(item.get('y',0)), z=float(item.get('z',0))))
    db.session.flush()
    for item in data['components']:
        primitives = item.get('geometry')
        if isinstance(primitives, list) and primitives:
            valid = []
            for primitive in primitives[:20]:
                if not isinstance(primitive, dict) or primitive.get('shape') not in ('box','cylinder','sphere','cone'):
                    continue
                try:
                    pos = [float(v) for v in primitive['position']]
                    size = [float(v) for v in primitive['size']]
                    rotation = [float(v) for v in primitive.get('rotation', [0,0,0])]
                    if not all(len(v)==3 for v in (pos,size,rotation)):
                        continue
                    if not all(math.isfinite(v) and abs(v)<=1000 for v in pos+size+rotation) or min(size)<=0:
                        continue
                    valid.append(dict(shape=primitive['shape'],position=pos,size=size,rotation=rotation))
                except (KeyError, TypeError, ValueError, OverflowError):
                    continue
            if valid:
                db.session.add(ComponentGeometry(project_id=project.id,component_code=item['code'],
                    primitives=json.dumps(valid)))
    codes = {c['code'] for c in data['components']}
    for link in data.get('connections', []):
        if isinstance(link, (list, tuple)) and len(link) >= 3 and link[0] in codes and link[1] in codes and link[0] != link[1]:
            db.session.add(Connection(
                project_id=project.id, source=link[0], target=link[1], relation=str(link[2])[:160]))
    db.session.commit()
    return jsonify(project_id=project.id, generation_mode=mode)

@bp.get('/api/projects/<int:project_id>')
def get_project(project_id):
    p = Project.query.get_or_404(project_id)
    comps = [{'code':c.code,'name':c.name,'material':c.material,'function':c.function,'category':c.category,'x':c.x,'y':c.y,'z':c.z} for c in p.components]
    geometry = {g.component_code: json.loads(g.primitives) for g in ComponentGeometry.query.filter_by(project_id=p.id).all()}
    for component in comps:
        component['geometry'] = geometry.get(component['code'], [])
    links = [{'source_id': c.source, 'target_id': c.target, 'relation': c.relation}
             for c in Connection.query.filter_by(project_id=p.id).all()]
    return jsonify(id=p.id,title=p.title,idea=p.idea,domain=p.domain,description=p.description,components=comps,connections=links,
      failures=[{'component_code':f.component_code,'failure_mode':f.failure_mode,'risk':f.risk,'rpn':f.rpn,'cause':f.cause,'recommendation':f.recommendation} for f in p.failures])

@bp.post('/api/projects/<int:project_id>/analyse')
def analyse(project_id):
    p = Project.query.get_or_404(project_id)
    Component.query.filter_by(project_id=p.id).all()
    FailurePrediction.query.filter_by(project_id=p.id).delete()
    components = [{'code':c.code,'name':c.name,'material':c.material,'function':c.function} for c in p.components]
    results = failure_analysis(components)
    for r in results:
        db.session.add(FailurePrediction(project_id=p.id, component_code=r['component_code'], failure_mode=r['failure_mode'],
          cause=r['cause'], effect=r['effect'], severity=r['severity'], occurrence=r['occurrence'], detection=r['detection'],
          rpn=r['rpn'], risk=r['risk'], recommendation=r['recommendation'], evidence=r['evidence']))
    db.session.commit()
    return jsonify(results=results, notice='Preliminary FMEA screening only; validate with datasheets, simulation and tests.')

@bp.get('/projects/<int:project_id>/report.pdf')
def report(project_id):
    p = Project.query.get_or_404(project_id)
    failures = FailurePrediction.query.filter_by(project_id=p.id).all()
    buf = BytesIO(); c = canvas.Canvas(buf, pagesize=letter); w,h = letter; y=h-52
    def line(text, leading=16):
        nonlocal y
        if y < 55: c.showPage(); y=h-52
        c.setFont('Helvetica', 9); c.drawString(48,y,str(text)[:115]); y-=leading
    c.setFont('Helvetica-Bold',16); c.drawString(48,y,'ProtoForge AI - Prototype Report'); y-=28
    c.setFont('Helvetica-Bold',12); c.drawString(48,y,p.title); y-=22
    line('Project idea: '+p.idea); line('Domain: '+p.domain); y-=6
    line('PROJECT DESCRIPTION'); line(p.description); y-=6
    line('COMPONENTS')
    for comp in p.components: line(f'{comp.code} | {comp.name} | Material: {comp.material} | {comp.function}')
    y-=6; line('PRELIMINARY FAILURE ANALYSIS')
    if not failures: line('No analysis has been generated. Run Analyse Failures in the application.')
    for f in failures:
        line(f'{f.component_code} | {f.failure_mode} | Risk: {f.risk} | RPN: {f.rpn}')
        line('Cause: '+f.cause); line('Recommendation: '+f.recommendation)
    y-=8; line('Disclaimer: This is preliminary rule-based screening, not certified engineering analysis or a service-life guarantee.')
    c.save(); buf.seek(0)
    return send_file(buf, mimetype='application/pdf', as_attachment=True, download_name=f'protoforge-project-{p.id}.pdf')

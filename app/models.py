from datetime import datetime, timezone
from . import db


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    idea = db.Column(db.Text, nullable=False)
    domain = db.Column(db.String(40), default='mixed')
    description = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    components = db.relationship('Component', backref='project', cascade='all, delete-orphan')
    failures = db.relationship('FailurePrediction', backref='project', cascade='all, delete-orphan')


class Component(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    code = db.Column(db.String(40), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    material = db.Column(db.String(120), default='Not specified')
    function = db.Column(db.Text, default='')
    category = db.Column(db.String(40), default='general')
    x = db.Column(db.Float, default=0)
    y = db.Column(db.Float, default=0)
    z = db.Column(db.Float, default=0)


class FailurePrediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    component_code = db.Column(db.String(40), nullable=False)
    failure_mode = db.Column(db.String(180), nullable=False)
    cause = db.Column(db.Text, default='')
    effect = db.Column(db.Text, default='')
    severity = db.Column(db.Integer, default=1)
    occurrence = db.Column(db.Integer, default=1)
    detection = db.Column(db.Integer, default=1)
    rpn = db.Column(db.Integer, default=1)
    risk = db.Column(db.String(20), default='Low')
    recommendation = db.Column(db.Text, default='')
    evidence = db.Column(db.Text, default='Rule-based screening; validate with engineering data.')

class Connection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    source = db.Column(db.String(40), nullable=False)
    target = db.Column(db.String(40), nullable=False)
    relation = db.Column(db.String(160), default='connects to')

class ComponentGeometry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    component_code = db.Column(db.String(40), nullable=False)
    primitives = db.Column(db.Text, nullable=False)

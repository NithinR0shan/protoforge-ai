import json
import os
import re
import requests


def slug_title(idea):
    words = re.findall(r'[A-Za-z0-9]+', idea)
    return ' '.join(words[:6]).title() or 'Untitled Prototype'


def infer_domain(idea):
    s = idea.lower()
    mech = any(w in s for w in ['bridge', 'gear', 'machine', 'frame', 'shaft', 'bearing', 'vehicle', 'mechanical', 'pump'])
    elec = any(w in s for w in ['iot', 'sensor', 'esp32', 'arduino', 'battery', 'circuit', 'electronic', 'irrigation', 'robot'])
    if mech and elec: return 'mixed'
    if mech: return 'mechanical'
    if elec: return 'electronics/iot'
    return 'software/general'


def default_components(idea):
    s = idea.lower()
    if any(w in s for w in ['irrigation', 'watering']):
        return [
            ('CMP-001','Soil Moisture Sensor','Sensor probe','Measures soil moisture and provides a signal to the controller.','Electrode / coated probe'),
            ('CMP-002','Microcontroller','Controller','Reads sensor data and controls the pump logic.','PCB and semiconductor package'),
            ('CMP-003','Relay Module','Switching','Switches pump power based on controller output.','Copper contacts and PCB'),
            ('CMP-004','Water Pump','Actuator','Moves water through the irrigation pipe.','Metal housing / polymer impeller'),
            ('CMP-005','Water Pipe','Fluid path','Carries water from the pump to the plants.','PVC or rated polymer'),
            ('CMP-006','Power Supply','Power','Supplies regulated electrical power.','Electrical/electronic assembly')]
    if any(w in s for w in ['rover','mobile robot','robot car','robotic car']):
        return [
            ('CMP-001','Robot Chassis','Structure','Supports the robot components.','Aluminium or polymer frame'),
            ('CMP-002','Drive Motors','Actuator','Drive the wheels to move the robot.','Geared DC motors'),
            ('CMP-003','Wheels','Motion','Provide traction and ground contact.','Rubber tyre / polymer hub'),
            ('CMP-004','Microcontroller','Controller','Processes sensor input and commands the drive.','PCB and semiconductor package'),
            ('CMP-005','Distance Sensor','Sensor','Measures obstacles in front of the robot.','Electronic sensor module'),
            ('CMP-006','Battery','Power','Supplies electrical energy to the robot.','Rechargeable battery pack')]
    if any(w in s for w in ['bridge', 'footbridge']):
        return [
            ('CMP-001','Deck','Load-bearing surface','Carries pedestrian or vehicle loads.','Reinforced concrete / steel'),
            ('CMP-002','Main Girder','Primary structure','Transfers deck loads to supports.','Structural steel'),
            ('CMP-003','Support / Pier','Foundation support','Transfers structural loads to the foundation.','Reinforced concrete'),
            ('CMP-004','Connection Plate','Joint','Connects structural members.','Structural steel'),
            ('CMP-005','Foundation','Ground support','Transfers loads into the soil.','Reinforced concrete')]
    return [
        ('CMP-001','Main Frame','Structure','Supports and locates the main assemblies.','Material not specified'),
        ('CMP-002','Controller','Control','Coordinates system operation.','PCB / electronic assembly'),
        ('CMP-003','Power Unit','Power','Provides energy to the system.','Material not specified'),
        ('CMP-004','Sensor / Input','Input','Collects operating information.','Material not specified'),
        ('CMP-005','Actuator / Output','Output','Performs the system action.','Material not specified')]


def build_project(idea):
    domain = infer_domain(idea)
    components = default_components(idea)
    title = slug_title(idea)
    description = (f'{title} is a proposed {domain} prototype. This concept is generated from the user brief. '
                   'Component selections and specifications are preliminary and must be reviewed before manufacture.')
    return {
        'title': title,
        'domain': domain,
        'description': description,
        'problem_statement': f'The project addresses the need described in: {idea}',
        'objectives': ['Translate the idea into a structured concept', 'Identify major components and their functions', 'Review component relationships and potential risks'],
        'components': [dict(code=c[0], name=c[1], category=c[2], function=c[3], material=c[4], x=(i%3)*2.4-2.4, y=(i//3)*1.8, z=0) for i,c in enumerate(components)],
        'connections': (
            [['CMP-001','CMP-002','sensor signal'], ['CMP-002','CMP-003','control signal'],
             ['CMP-003','CMP-004','switches power'], ['CMP-004','CMP-005','fluid flow'],
             ['CMP-006','CMP-002','supplies power']] if any(w in idea.lower() for w in ['irrigation','watering']) else
            [['CMP-001','CMP-002','transfers load'], ['CMP-002','CMP-003','transfers load'],
             ['CMP-004','CMP-002','connects members'], ['CMP-003','CMP-005','transfers load']] if 'bridge' in idea.lower() else
            [['CMP-001','CMP-002','supports'], ['CMP-002','CMP-003','drives'],
             ['CMP-004','CMP-002','controls'], ['CMP-005','CMP-004','sensor signal'],
             ['CMP-006','CMP-004','supplies power']] if any(w in idea.lower() for w in ['rover','mobile robot','robot car','robotic car']) else
            [['CMP-001','CMP-002','supports'], ['CMP-003','CMP-002','supplies power'],
             ['CMP-004','CMP-002','input signal'], ['CMP-002','CMP-005','control signal']]
        )
    }


def enrich_with_llm(project):
    """Optional OpenAI-compatible endpoint. Returns rule-based project if not configured or on error."""
    base = os.getenv('LLM_BASE_URL', '').strip()
    key = os.getenv('LLM_API_KEY', '').strip()
    model = os.getenv('LLM_MODEL', '').strip()
    if not (base and key and model):
        return project, 'rule-based'
    prompt = ('Improve this prototype concept. Return JSON only with keys title, description, objectives, '
              'components (each: code,name,category,function,material,x,y,z,geometry), connections (arrays of source,target,relationship). '
              'For each physical component provide geometry as a list of up to 20 primitives describing its actual shape. '
              'Each primitive has shape (box, cylinder, sphere or cone), position [x,y,z], size [width,height,depth], '
              'and optional rotation [x,y,z] in radians. Use shared assembly coordinates with Y up and arrange parts '
              'where they belong in the described prototype. Cylinder and cone axes are Y. '
              'Use approximate illustrative dimensions. Omit geometry for purely software components. '
              'Do not invent certified specifications. Mark unknown materials as Not specified. Input:\n' + json.dumps(project))
    try:
        response = requests.post(base.rstrip('/') + '/chat/completions', headers={'Authorization': f'Bearer {key}'},
            json={'model': model, 'temperature': 0.2, 'messages': [{'role':'user','content':prompt}]}, timeout=45)
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content']
        content = content.strip().removeprefix('```json').removesuffix('```').strip()
        data = json.loads(content)
        for field in ['title','description','components','connections']:
            if field not in data: raise ValueError(f'Missing {field}')
        project.update(data)
        return project, 'llm'
    except Exception:
        return project, 'rule-based-fallback'


def failure_analysis(components):
    """Preliminary FMEA screening. Scores are heuristic, not measured probabilities."""
    results = []
    rules = [
      (['pump','motor','actuator'], 'Overheating or mechanical wear', 'Excess load, inadequate cooling, poor lubrication or operation beyond rating.', 'Unexpected stoppage or reduced performance.', 7, 4, 5, 'Check duty cycle and rated load; provide suitable cooling and maintenance.'),
      (['pipe','hose'], 'Leakage, cracking or blockage', 'Pressure outside rating, chemical incompatibility, ageing or poor joints.', 'Loss of fluid, reduced performance or water damage.', 6, 4, 4, 'Verify pressure and chemical compatibility; use rated pipe and inspect joints.'),
      (['sensor'], 'Drift or incorrect readings', 'Contamination, calibration drift, moisture ingress or electrical noise.', 'Incorrect control decisions or unreliable measurements.', 6, 5, 5, 'Add calibration checks, suitable enclosure and plausibility checks.'),
      (['battery','power'], 'Capacity loss or power interruption', 'Ageing, excessive temperature, overload or unsuitable charging.', 'Reduced runtime or unexpected shutdown.', 7, 4, 4, 'Use a correctly rated supply, thermal protection and condition monitoring.'),
      (['relay','switch'], 'Contact wear or switching failure', 'Switching current exceeds rating, arcing or frequent cycling.', 'Load may not switch reliably.', 7, 3, 5, 'Select a rated switching device and provide suitable suppression/protection.'),
      (['bearing','shaft','gear'], 'Fatigue, wear or misalignment', 'Repeated loading, poor lubrication, contamination or alignment error.', 'Noise, vibration, heat or loss of motion.', 8, 4, 6, 'Check loads, alignment, lubrication and fatigue life using engineering analysis.'),
      (['frame','girder','deck','support','foundation','plate'], 'Excessive stress, deformation or fatigue cracking', 'Overloading, stress concentration, poor joints, corrosion or repeated loading.', 'Loss of stiffness and potentially serious structural damage.', 10, 3, 7, 'Perform code-compliant structural analysis and independent engineering review.'),
      (['controller','microcontroller','pcb'], 'Electronic malfunction or thermal damage', 'Overvoltage, overheating, moisture or electromagnetic interference.', 'Control interruption or unexpected system behaviour.', 8, 3, 5, 'Verify electrical ratings, enclosure protection, thermal design and watchdog handling.')]
    for comp in components:
        name = comp['name'].lower()
        matched = next((r for r in rules if any(k in name for k in r[0])), None)
        if matched:
            _, mode, cause, effect, sev, occ, det, rec = matched
        else:
            mode, cause, effect, sev, occ, det, rec = ('Uncharacterized component failure', 'Insufficient component specifications and operating data.', 'Performance may degrade or the component may stop functioning.', 5, 3, 8, 'Provide manufacturer datasheet, operating limits and test evidence before detailed assessment.')
        rpn = sev * occ * det
        risk = 'High' if rpn >= 200 else ('Medium' if rpn >= 100 else 'Low')
        results.append(dict(component_code=comp['code'], component=comp['name'], failure_mode=mode, cause=cause,
          effect=effect, severity=sev, occurrence=occ, detection=det, rpn=rpn, risk=risk, recommendation=rec,
          evidence='Preliminary rule-based FMEA screening. Not a validated failure probability or service-life estimate.'))
    return results

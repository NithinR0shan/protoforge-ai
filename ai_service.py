import os, json, requests

def demo(title, idea, domain):
    comps = [
      {"name":"Input Interface","category":"Software","description":"Collects and validates user input."},
      {"name":"Processing Engine","category":"Core logic","description":"Applies the main project rules and processing."},
      {"name":"Database","category":"Storage","description":"Stores user, project and result data."},
      {"name":"Output Interface","category":"Software","description":"Displays results, alerts and reports."}
    ]
    links = None
    text = (title + " " + idea).lower()
    if any(w in text for w in ["irrigation", "watering"]):
        comps = [
          {"name":"Soil Moisture Sensor","category":"Sensor","description":"Measures soil moisture in the planting bed."},
          {"name":"Microcontroller","category":"Controller","description":"Reads the sensor and controls the pump."},
          {"name":"Relay Module","category":"Switching","description":"Switches pump power."},
          {"name":"Water Pump","category":"Actuator","description":"Moves water into the irrigation pipe."},
          {"name":"Water Pipe","category":"Fluid path","description":"Delivers water to the planting bed."},
          {"name":"Power Supply","category":"Power","description":"Provides electrical power to the system."}]
        links = [(0,1,"sends sensor data to"),(1,2,"controls"),(2,3,"switches power to"),
                 (3,4,"supplies water to"),(5,1,"supplies power to")]
    elif "bridge" in text:
        comps = [
          {"name":"Deck","category":"Structure","description":"Provides the bridge surface."},
          {"name":"Main Girder","category":"Structure","description":"Transfers deck loads to supports."},
          {"name":"Support Pier","category":"Structure","description":"Supports the girders."},
          {"name":"Connection Plate","category":"Joint","description":"Connects structural members."},
          {"name":"Foundation","category":"Structure","description":"Transfers loads to the ground."}]
        links = [(0,1,"transfers load to"),(1,2,"transfers load to"),(3,1,"connects"),(2,4,"transfers load to")]
    elif any(w in text for w in ["rover","mobile robot","robot car","robotic car"]):
        comps = [
          {"name":"Robot Chassis","category":"Structure","description":"Supports the robot components."},
          {"name":"Drive Motors","category":"Actuator","description":"Drive the wheels."},
          {"name":"Wheels","category":"Motion","description":"Provide traction."},
          {"name":"Microcontroller","category":"Controller","description":"Controls the drive motors."},
          {"name":"Distance Sensor","category":"Sensor","description":"Measures distance to obstacles."},
          {"name":"Battery","category":"Power","description":"Supplies power to the robot."}]
        links = [(0,1,"supports"),(1,2,"drives"),(3,1,"controls"),(4,3,"sends data to"),(5,3,"powers")]
    return {
      "summary": f"{title} is a {domain} project concept based on: {idea}",
      "problem": idea,
      "solution": f"Build {title} as a modular system with input, processing, storage and output layers.",
      "components": comps,
      "relationships": ([{"source":comps[a]["name"],"target":comps[b]["name"],"type":t} for a,b,t in links] if links else [
        {"source":"Input Interface","target":"Processing Engine","type":"sends validated data to"},
        {"source":"Processing Engine","target":"Database","type":"reads and writes"},
        {"source":"Processing Engine","target":"Output Interface","type":"sends results to"}
      ]),
      "architecture":"User Interface → Flask API → Processing Layer → SQLite Database",
      "documentation": f"# {title}\n\n## Overview\n{title} is a {domain} project.\n\n## Problem\n{idea}\n\n## Proposed solution\nA modular application with input, processing, storage and output layers.\n\n## Architecture\nUser Interface → Flask API → Processing Layer → SQLite Database"
    }

def generate(title, idea, domain):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return demo(title, idea, domain), "Demo mode: no Gemini API key configured"
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    prompt = f'''Return only valid JSON with keys summary, problem, solution, components, relationships, architecture, documentation.
components must be objects with name, category, description and optional geometry.
For each physical component provide geometry as a list of up to 20 primitives. Each primitive has
shape (box, cylinder, sphere or cone), position [x,y,z], size [width,height,depth], and optional
rotation [x,y,z] in radians. Use shared assembly coordinates with Y up, arranging parts in their
assembled positions. Use illustrative dimensions and omit geometry for purely software components.
relationships must have source, target, type.
Create a realistic student project blueprint.
Title: {title}
Domain: {domain}
Idea: {idea}'''
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        r = requests.post(url, params={"key":key},
          json={"contents":[{"parts":[{"text":prompt}]}],
                "generationConfig":{"responseMimeType":"application/json"}}, timeout=60)
        r.raise_for_status()
        result = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        return result, f"Generated using Gemini {model}"
    except Exception as exc:
        return demo(title, idea, domain), f"Demo fallback: AI request failed ({str(exc)[:100]})"

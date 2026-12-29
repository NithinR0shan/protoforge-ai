window.createAssemblyPreview = function(mount, sceneData, detail, resetButton) {
  if (!mount) return;
  if (!window.THREE) {
    mount.textContent = 'The 3D library could not load. Check your connection and refresh.';
    return;
  }
  const {parts, relationships} = sceneData;
  if (!parts.length) { mount.textContent = 'No components available.'; return; }
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101a2c);
  const camera = new THREE.PerspectiveCamera(42, 1, .1, 100);
  let renderer;
  try { renderer = new THREE.WebGLRenderer({antialias:true}); }
  catch (_) { mount.textContent = 'WebGL is unavailable in this browser.'; return; }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  mount.appendChild(renderer.domElement);
  scene.add(new THREE.HemisphereLight(0xc9eaff, 0x343051, 1.8));
  const sun = new THREE.DirectionalLight(0xffffff, 2);
  sun.position.set(5, 9, 6); scene.add(sun);
  const assembly = new THREE.Group(); scene.add(assembly);
  const selectable = [], nodes = new Map();
  const palette = [0x65cfd4, 0x9385ed, 0xf3ad65, 0x77c99d, 0xe88daf];
  const material = color => new THREE.MeshStandardMaterial({color, roughness:.48, metalness:.22});
  const dark = material(0x263953), metal = material(0x9eafc4);
  function mesh(parent, geometry, mat, x, y, z) {
    const obj = new THREE.Mesh(geometry, mat);
    obj.position.set(x,y,z); parent.add(obj); return obj;
  }
  function box(parent, mat, x,y,z, a,b,c) {
    return mesh(parent,new THREE.BoxGeometry(a,b,c),mat,x,y,z);
  }
  function cylinder(parent, mat, x,y,z, r,h) {
    return mesh(parent,new THREE.CylinderGeometry(r,r,h,24),mat,x,y,z);
  }
  function label(text) {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    ctx.font = 'bold 26px sans-serif';
    const short = text.length > 24 ? text.slice(0,23) + 'â€¦' : text;
    canvas.width = Math.ceil(ctx.measureText(short).width + 28); canvas.height = 44;
    ctx.fillStyle = '#182b44'; ctx.fillRect(0,0,canvas.width,44);
    ctx.strokeStyle = '#6484a6'; ctx.strokeRect(1,1,canvas.width-2,42);
    ctx.font = 'bold 26px sans-serif'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#f1f6ff'; ctx.fillText(short,14,23);
    const texture = new THREE.CanvasTexture(canvas);
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({map:texture, depthTest:false}));
    sprite.scale.set(canvas.width / 110, .4, 1); return sprite;
  }
  function model(node, part, accent) {
    const kind = (part.name + ' ' + part.category).toLowerCase();
    if (/sensor|detector|probe/.test(kind)) {
      box(node,accent,0,-.12,0,.9,.24,.65);
      cylinder(node,metal,0,.18,0,.23,.4);
      cylinder(node,dark,0,.4,0,.15,.06);
    } else if (/motor|pump|fan|actuator/.test(kind)) {
      const body = cylinder(node,accent,0,0,0,.34,.83);
      body.rotation.z = Math.PI/2;
      const shaft = cylinder(node,metal,.52,0,0,.11,.3);
      shaft.rotation.z = Math.PI/2;
      box(node,dark,0,-.34,0,.8,.18,.56);
    } else if (/pipe|hose|fluid path/.test(kind)) {
      const tube = mesh(node,new THREE.CylinderGeometry(.22,.22,1,24,1,true),accent,0,0,0);
      tube.rotation.z=Math.PI/2;
      for (const x of [-.48,.48]) {
        const ring=mesh(node,new THREE.TorusGeometry(.22,.055,10,24),metal,x,0,0);
        ring.rotation.y=Math.PI/2;
      }
    } else if (/girder|beam|frame|deck|foundation|pier|structur|support/.test(kind)) {
      box(node,accent,0,-.25,0,1,.14,.68);
      box(node,accent,0,0,0,.16,.5,.58);
      box(node,accent,0,.25,0,1,.14,.68);
    } else if (/relay|switch/.test(kind)) {
      box(node,accent,0,-.25,0,1,.12,.74);
      box(node,dark,0,.02,0,.65,.42,.5);
      for (const x of [-.4,.4]) for (const z of [-.22,.22])
        box(node,metal,x,-.1,z,.12,.16,.12);
    } else if (/battery|power supply|power unit|capacitor/.test(kind)) {
      box(node,accent,0,0,0,.92,.7,.6);
      for (const x of [-.28,.28]) cylinder(node,metal,x,.39,0,.1,.1);
    } else if (/database|storage|server|memory/.test(kind)) {
      for (let i=0;i<3;i++) {
        box(node,accent,0,-.25+i*.27,0,.9,.21,.65);
        box(node,dark,-.27,-.25+i*.27,.34,.13,.08,.03);
      }
    } else if (/interface|display|screen|output/.test(kind)) {
      box(node,dark,0,.05,0,.96,.7,.14);
      box(node,accent,0,.06,.08,.8,.53,.025);
      box(node,metal,0,-.34,0,.15,.23,.15);
    } else {
      box(node,accent,0,-.2,0,1,.13,.74);
      box(node,dark,0,.02,0,.48,.32,.42);
      for (const x of [-.4,.4]) for (const z of [-.22,0,.22])
        box(node,metal,x,-.08,z,.12,.12,.08);
    }
  }
  // Build a spatial assembly from the available component descriptions.
  const terms = parts.map(p => (p.name+' '+p.category).toLowerCase());
  const custom = parts.some(p=>Array.isArray(p.geometry) && p.geometry.length);
  const irrigation = terms.some(t => /pump/.test(t)) && terms.some(t => /pipe|soil|moisture/.test(t));
  const bridge = terms.some(t => /girder|deck/.test(t)) && terms.some(t => /pier|foundation|support/.test(t));
  const rover = terms.some(t=>/chassis/.test(t)) && terms.some(t=>/wheel/.test(t));
  const cols = Math.ceil(Math.sqrt(parts.length));
  const rows = Math.ceil(parts.length/cols);
  const base = material(0x354761), soil = material(0x785337), water = material(0x38a9d0);
  function tube(parent, mat, points, radius) {
    const path = new THREE.CatmullRomCurve3(points.map(p=>new THREE.Vector3(...p)));
    return mesh(parent,new THREE.TubeGeometry(path,32,radius,12,false),mat,0,0,0);
  }
  if (custom) {
    // Geometry supplied by the prototype generator uses shared coordinates.
  } else if (irrigation) {
    box(assembly,base,0,-.7,0,6.7,.24,3.8);
    box(assembly,soil,-2,-.48,.45,2.15,.22,2.5);
    box(assembly,dark,.05,-.45,-.9,1.9,.2,1.35);
    // Plant stems and leaves establish the irrigated bed.
    const leaf=material(0x68ad70);
    for (const x of [-2.6,-1.7]) for (const z of [-.25,.65,1.35]) {
      cylinder(assembly,leaf,x,-.12,z,.035,.5);
      const crown=mesh(assembly,new THREE.SphereGeometry(.18,12,8),leaf,x,.13,z);
      crown.scale.set(1,.65,1);
    }
  } else if (bridge) {
    box(assembly,base,0,-1.3,0,7.1,.2,3.1);
    box(assembly,water,0,-1.18,0,6.8,.035,2.85);
  } else if (rover) {
    box(assembly,base,0,-1.02,0,4.8,.12,3.5);
  } else {
    const width=Math.max(2.6,cols*1.9+.5), depth=Math.max(2.6,rows*1.8+.5);
    box(assembly,base,0,-.66,0,width,.18,depth);
  }
  function location(kind,i) {
    if (irrigation) {
      if (/sensor|probe|moisture/.test(kind)) return [-1.9,0,.65];
      if (/controller|processor|arduino|esp32/.test(kind)) return [-.35,0,-.9];
      if (/relay|switch/.test(kind)) return [.75,0,-.9];
      if (/pump|motor/.test(kind)) return [1.45,0,.45];
      if (/pipe|hose|fluid path/.test(kind)) return [2.35,0,.45];
      if (/power|battery/.test(kind)) return [2.35,0,-.95];
    }
    if (bridge) {
      if (/deck/.test(kind)) return [0,.55,0];
      if (/girder|beam/.test(kind)) return [0,.28,0];
      if (/pier|support/.test(kind)) return [0,-.4,0];
      if (/foundation/.test(kind)) return [0,-1.02,0];
      if (/plate|joint|connection/.test(kind)) return [2.25,.42,0];
    }
    if (rover) {
      if (/chassis/.test(kind)) return [0,0,0];
      if (/wheel/.test(kind)) return [0,0,0];
      if (/motor|drive/.test(kind)) return [0,0,0];
      if (/controller|microcontroller/.test(kind)) return [-.4,.23,0];
      if (/sensor/.test(kind)) return [1.25,.22,0];
      if (/battery|power/.test(kind)) return [-1.05,.2,0];
    }
    return [(i%cols-(cols-1)/2)*1.9,0,(Math.floor(i/cols)-(rows-1)/2)*1.8];
  }
  function bridgeModel(node,kind,accent) {
    if (/deck/.test(kind)) {
      box(node,accent,0,0,0,5.9,.18,1.65);
      for (const z of [-.77,.77]) {
        box(node,metal,0,.29,z,5.9,.045,.045);
        for (let x=-2.8;x<=2.8;x+=.8) box(node,metal,x,.15,z,.04,.3,.04);
      }
    } else if (/girder|beam/.test(kind)) {
      for (const z of [-.55,.55]) {
        box(node,accent,0,0,z,5.7,.24,.12);
        box(node,accent,0,-.13,z,5.7,.06,.26);
      }
    } else if (/pier|support/.test(kind)) {
      for (const x of [-2.25,2.25]) box(node,accent,x,0,0,.38,1.1,1.35);
    } else if (/foundation/.test(kind)) {
      for (const x of [-2.25,2.25]) box(node,accent,x,0,0,1,.22,1.75);
    } else model(node,{name:kind,category:''},accent);
  }
  function roverModel(node,kind,accent,part) {
    if (/chassis/.test(kind)) {
      box(node,accent,0,-.22,0,3,.17,1.5);
      for(const z of [-.65,.65]) box(node,metal,0,-.05,z,2.8,.09,.08);
    } else if (/wheel/.test(kind)) {
      for(const x of [-1,1]) for(const z of [-.93,.93]) {
        const tyre=cylinder(node,dark,x,-.42,z,.39,.24); tyre.rotation.x=Math.PI/2;
        const hub=cylinder(node,accent,x,-.42,z,.19,.26); hub.rotation.x=Math.PI/2;
      }
    } else if (/motor|drive/.test(kind)) {
      for(const x of [-1,1]) for(const z of [-.58,.58]) {
        const motor=cylinder(node,metal,x,-.04,z,.15,.4); motor.rotation.x=Math.PI/2;
      }
    } else model(node,part,accent);
  }
  function generatedModel(node,part,accent) {
    const shapes=part.geometry || [];
    if (!shapes.length) { model(node,part,accent); return; }
    const origin=node.position;
    for (const shape of shapes) {
      const geo=shape.shape==='box' ? new THREE.BoxGeometry(1,1,1) :
        shape.shape==='cylinder' ? new THREE.CylinderGeometry(.5,.5,1,32) :
        shape.shape==='cone' ? new THREE.ConeGeometry(.5,1,32) :
        new THREE.SphereGeometry(.5,24,16);
      const obj=mesh(node,geo,accent,...shape.position);
      obj.position.sub(origin); obj.scale.set(...shape.size);
      obj.rotation.set(...(shape.rotation || [0,0,0]));
    }
  }
  parts.forEach((part,i) => {
    const node=new THREE.Group(), kind=terms[i];
    if (custom && part.geometry?.length) node.position.set(...part.geometry[0].position);
    else if (custom) node.position.set(i*2,0,0);
    else node.position.set(...location(kind,i));
    assembly.add(node); nodes.set(part.id,node);
    const accent=material(palette[i%palette.length]);
    if (custom) generatedModel(node,part,accent);
    else if (rover) roverModel(node,kind,accent,part);
    else if (bridge) bridgeModel(node,kind,accent);
    else if (irrigation && /sensor|probe|moisture/.test(kind)) {
      box(node,accent,0,.12,0,.38,.3,.23);
      for (const x of [-.12,.12]) box(node,metal,x,-.23,0,.065,.5,.1);
    } else if (irrigation && /pipe|hose|fluid path/.test(kind)) {
      tube(node,accent,[[-.7,0,0],[.3,0,0],[.45,0,1.1],[.45,0,1.25]],.11);
      tube(node,accent,[[.45,0,.65],[-.4,0,.65],[-2.1,0,.65],[-3.2,0,.65]],.075);
    } else model(node,part,accent);
    node.traverse(obj=>{ if(obj.isMesh){ obj.userData.part=part; selectable.push(obj); } });
    const tag=label(String(i+1).padStart(2,'0')+' '+part.name);
    if (custom) {
      const localBounds=new THREE.Box3().setFromObject(node);
      const top=localBounds.max.y-node.position.y;
      tag.position.set(0,top+.32,0);
    } else if (bridge) {
      tag.position.set((i-(parts.length-1)/2)*1.15,1.15-node.position.y,0);
    } else if (rover && /chassis|wheel|motor/.test(kind)) {
      tag.position.set((i-(parts.length-1)/2)*.9,.95,0);
    } else tag.position.set(0,.65,0);
    node.add(tag);
  });
  const linkGroup=new THREE.Group(); assembly.add(linkGroup);
  relationships.forEach(rel => {
    const a=nodes.get(rel.source_id), b=nodes.get(rel.target_id);
    if(!a || !b) return;
    const start=a.position.clone(), end=b.position.clone();
    if (!custom) start.y=end.y=bridge?-1.15:-.54;
    const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints([start,end]),
      new THREE.LineBasicMaterial({color:0x76cdd8,transparent:true,opacity:.75}));
    linkGroup.add(line);
  });
  const customBounds=custom ? new THREE.Box3().setFromObject(assembly) : null;
  const customSize=custom ? customBounds.getSize(new THREE.Vector3()) : null;
  const gridSize=custom ? Math.min(200,Math.max(8,customSize.x+4,customSize.z+4)) : bridge?9:rover?7:Math.max(8,cols*2+3,rows*2+3);
  const grid=new THREE.GridHelper(gridSize,Math.ceil(gridSize),0x445574,0x24344e);
  grid.position.y=custom ? customBounds.min.y-.1 : bridge?-1.42:rover?-1.09:-.81;
  if (custom) { const c=customBounds.getCenter(new THREE.Vector3()); grid.position.x=c.x; grid.position.z=c.z; }
  scene.add(grid);
  // Fit the complete assembly, including labels, at every viewport size.
  assembly.updateMatrixWorld(true);
  const bounds = new THREE.Box3().setFromObject(assembly);
  const center = bounds.getCenter(new THREE.Vector3());
  const radius = Math.max(bounds.getSize(new THREE.Vector3()).length()/2,1);
  assembly.position.sub(center);
  grid.position.y -= center.y;
  let yaw = .42, pitch = .58, zoom = 1, dragging = false, moved = false, lastX, lastY;
  function resize() {
    const w = mount.clientWidth, h = mount.clientHeight;
    if (!w || !h) return;
    camera.aspect = w/h; camera.updateProjectionMatrix();
    renderer.setSize(w,h,false);
  }
  function reset() { yaw=.42; pitch=.58; zoom=1; }
  resetButton?.addEventListener('click',reset);
  renderer.domElement.addEventListener('pointerdown',e => {
    dragging=true; moved=false; lastX=e.clientX; lastY=e.clientY;
    renderer.domElement.setPointerCapture(e.pointerId);
  });
  renderer.domElement.addEventListener('pointermove',e => {
    if (!dragging) return;
    const dx=e.clientX-lastX, dy=e.clientY-lastY;
    if (Math.abs(dx)+Math.abs(dy)>2) moved=true;
    yaw-=dx*.008; pitch=Math.max(-1.35,Math.min(1.35,pitch+dy*.008));
    lastX=e.clientX; lastY=e.clientY;
  });
  const ray = new THREE.Raycaster(), pointer = new THREE.Vector2();
  renderer.domElement.addEventListener('pointerup',e => {
    if (dragging && !moved) {
      const rect=renderer.domElement.getBoundingClientRect();
      pointer.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);
      ray.setFromCamera(pointer,camera);
      const hit=ray.intersectObjects(selectable,false)[0];
      if (hit && detail) {
        const p=hit.object.userData.part;
        detail.textContent=p.name+' Â· '+p.category+' â€” '+p.description;
      }
    }
    dragging=false;
  });
  renderer.domElement.addEventListener('pointercancel',()=>dragging=false);
  renderer.domElement.addEventListener('wheel',e => {
    e.preventDefault(); zoom=Math.max(.55,Math.min(3,zoom*Math.exp(e.deltaY*.0015)));
  },{passive:false});
  mount.addEventListener('keydown',e => {
    if (e.key==='Home') { e.preventDefault(); reset(); }
    if (e.key==='+' || e.key==='=') zoom=Math.max(.55,zoom*.9);
    if (e.key==='-') zoom=Math.min(3,zoom*1.1);
  });
  const observer = new ResizeObserver(resize); observer.observe(mount); resize();
  let frame;
  function animate() {
    frame = requestAnimationFrame(animate);
    const v=THREE.MathUtils.degToRad(camera.fov/2);
    const angle=Math.min(v,Math.atan(Math.tan(v)*camera.aspect));
    const distance=radius/Math.sin(angle)*1.12*zoom;
    camera.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)).multiplyScalar(distance);
    camera.far=Math.max(100,distance+radius*5); camera.updateProjectionMatrix();
    camera.lookAt(0,0,0); renderer.render(scene,camera);
  }
  animate();
  return function dispose() {
    cancelAnimationFrame(frame); observer.disconnect();
    resetButton?.removeEventListener('click',reset);
    scene.traverse(obj => {
      obj.geometry?.dispose();
      if (obj.material) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach(mat => { mat.map?.dispose(); mat.dispose(); });
      }
    });
    renderer.dispose(); renderer.domElement.remove();
  };
};
(() => {
  const data = document.getElementById('parts-data');
  if (data) window.createAssemblyPreview(document.getElementById('scene'),
    JSON.parse(data.textContent), document.getElementById('scene-detail'),
    document.getElementById('reset-scene'));
})();


// 3DAEL v0.3 runtime injector. harness/run.py appends this file to three.module.js (r170),
// so WebGLRenderer, Box3 and Vector3 are in scope. It mutates the scene inside each
// renderer.render() call and restores it after, so the artifact's own animation code
// never sees the mutation. Config comes from globalThis.__3DAEL = {op, m}.
{
  const cfg = globalThis.__3DAEL || { op: 'none', m: 0 };
  const box = new Box3(), size = new Vector3();
  let subject = null, subjectH = 0, frame = 0;

  // Subject = object tagged userData.subject, else the largest non-flat mesh.
  // ponytail: largest-mesh fallback is a heuristic; untagged scenes with a big backdrop pick the backdrop.
  function findSubject(scene) {
    let tagged = null, best = null, bestVol = 0;
    scene.traverse(o => {
      if (o.userData && o.userData.subject && !tagged) tagged = o;
      if (!o.isMesh) return;
      box.setFromObject(o).getSize(size);
      const vol = size.x * size.y * size.z;
      if (size.y > 0.02 * Math.max(size.x, size.z) && vol > bestVol) { bestVol = vol; best = o; }
    });
    return tagged || best;
  }

  function floorTop(scene) { // highest top of any flat mesh = the ground
    let top = -Infinity;
    scene.traverse(o => {
      if (!o.isMesh || o === subject) return;
      box.setFromObject(o).getSize(size);
      if (size.y <= 0.02 * Math.max(size.x, size.z) && Math.max(size.x, size.z) > subjectH) top = Math.max(top, box.max.y);
    });
    return top;
  }

  function subjectMaterials() {
    const out = [];
    subject.traverse(o => { if (o.isMesh) for (const mt of [].concat(o.material)) if ('roughness' in mt) out.push(mt); });
    return out;
  }

  function apply(scene, camera) {
    const m = cfg.m, undo = [];
    if (cfg.op === 'floating') {
      const d = m * 0.5 * subjectH;
      subject.position.y += d; undo.push(() => { subject.position.y -= d; });
    } else if (cfg.op === 'shadow') {
      scene.traverse(o => {
        if (o.isLight && o.castShadow) { const s = o.shadow.intensity; o.shadow.intensity = s * (1 - m); undo.push(() => { o.shadow.intensity = s; }); }
      });
    } else if (cfg.op === 'roughness') {
      for (const mt of subjectMaterials()) { const r = mt.roughness; mt.roughness = r * (1 - m); undo.push(() => { mt.roughness = r; }); }
    } else if (cfg.op === 'fov' && camera.isPerspectiveCamera) {
      const f = camera.fov; camera.fov = f * (1 - 0.5 * m); camera.updateProjectionMatrix();
      undo.push(() => { camera.fov = f; camera.updateProjectionMatrix(); });
    }
    return undo;
  }

  // r170 assigns render() in the constructor, not on the prototype. Rebind the live
  // export to a subclass that wraps each instance's render(); importers see the subclass.
  const Base = WebGLRenderer;
  WebGLRenderer = class extends Base {
    constructor(...args) { super(...args); const render = this.render; this.render = (s, c) => hooked.call(this, render, s, c); }
  };
  function hooked(render, scene, camera) {
    if (!subject) {
      subject = findSubject(scene);
      if (subject) { box.setFromObject(subject).getSize(size); subjectH = size.y; }
    }
    const undo = subject ? apply(scene, camera) : [];
    if (subject && frame++ % 30 === 0) {
      const ground = floorTop(scene); // floorTop reuses `box`, so measure the subject after it
      box.setFromObject(subject);
      globalThis.__3DAEL_STATE = {
        op: cfg.op, m: cfg.m, frame,
        subject: subject.name || subject.type,
        subjectBox: { min: box.min.toArray(), max: box.max.toArray() },
        floorGap: Number.isFinite(ground) ? box.min.y - ground : null,
        fov: camera.fov ?? null,
        shadowLights: (() => { let n = 0; scene.traverse(o => { if (o.isLight && o.castShadow) n++; }); return n; })(),
      };
    }
    try { return render.call(this, scene, camera); } finally { for (const u of undo.reverse()) u(); }
  }
}

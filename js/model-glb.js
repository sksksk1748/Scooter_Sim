// 讀取 Blender 做的模型（models/cygnus4.glb，由 blender/build_cygnus4.py 產生）。
// 載入後把材質換成遊戲自己的 CY.M（名稱相同），依零件 ID 拆開給 scooter.js 使用，
// 並找出會動的節點（名稱 a_<零件>_<動畫>、自訂屬性 anim）。
// 模型載入失敗（離線、解碼器被擋）時，scooter.js 會改用 model-*.js 的程式建模。
(function () {
  const L = { parts: null, error: null, source: 'procedural' };
  CY.model = L;
  const DRACO_PATH = 'https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/libs/draco/gltf/';
  let bufPromise = null;

  // 線上版用 fetch 讀 .glb；直接開檔（file://）時 fetch 不能用，改載入 base64 版的 script
  function fetchBuffer() {
    if (location.protocol === 'http:' || location.protocol === 'https:') {
      return fetch('models/cygnus4.glb').then((r) => {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.arrayBuffer();
      });
    }
    return new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = 'models/cygnus4.glb.js';
      s.onload = () => {
        const b64 = window.CY_MODEL_B64;
        window.CY_MODEL_B64 = undefined;
        if (!b64) { reject(new Error('模型資料是空的')); return; }
        const bin = atob(b64);
        const u8 = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
        resolve(u8.buffer);
      };
      s.onerror = () => reject(new Error('找不到 models/cygnus4.glb.js'));
      document.head.appendChild(s);
    });
  }
  // 越早開始下載越好（和字型載入同時進行）
  L.prefetch = () => {
    if (!bufPromise) bufPromise = fetchBuffer();
    bufPromise.catch(() => {});
    return bufPromise;
  };

  const vec = (s) => {
    const a = String(s || '0,0,0').split(',').map(Number);
    return new THREE.Vector3(a[0] || 0, a[1] || 0, a[2] || 0);
  };

  // 開放曲面用的雙面材質（自發光材質由 run.js 直接改 CY.M，所以改原本那份）
  const dsCache = new Map();
  function doubleSided(m) {
    if (m.side === THREE.DoubleSide) return m;
    if (m.userData.selfLit) { m.side = THREE.DoubleSide; return m; }
    if (!dsCache.has(m)) {
      const c = L.cloneMat(m);
      c.side = THREE.DoubleSide;
      dsCache.set(m, c);
    }
    return dsCache.get(m);
  }

  // Blender 烘焙的 AO 存在頂點色 R：只壓暗縫隙裡的環境光與反射，直射光壓一點點，不改材質本身的顏色
  const AO_HOOK = (shader) => {
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <color_fragment>', '')
      .replace('#include <aomap_fragment>', [
        '#include <aomap_fragment>',
        'float bakedAO = vColor.r;',
        'reflectedLight.indirectDiffuse *= bakedAO;',
        'reflectedLight.indirectSpecular *= bakedAO;',
        'reflectedLight.directDiffuse *= mix(1.0, bakedAO, 0.4);',
        'reflectedLight.directSpecular *= mix(1.0, bakedAO, 0.4);',
      ].join('\n'));
  };
  // clone() 不會帶上 onBeforeCompile，複製材質一律走這裡
  L.cloneMat = (m) => {
    const c = m.clone();
    c.userData = Object.assign({}, m.userData);
    if (m.userData.bakedAO) {
      c.onBeforeCompile = AO_HOOK;
      c.customProgramCacheKey = () => 'bakedAO';
    }
    return c;
  };
  const aoCache = new Map();
  function withAO(m) {
    if (m.userData.selfLit || m.transparent || !('roughness' in m)) return m;
    if (!aoCache.has(m)) {
      const c = m.clone();
      c.userData = Object.assign({}, m.userData, { bakedAO: true });
      c.vertexColors = true;
      c.onBeforeCompile = AO_HOOK;
      c.customProgramCacheKey = () => 'bakedAO';
      aoCache.set(m, c);
    }
    return aoCache.get(m);
  }
  // glTF 的 COLOR_0 可能是正規化整數、RGBA；統一成 Float32 RGB，之後合併網格才不會因型別不同失敗
  function aoAttr(geo) {
    const a = geo.getAttribute('color');
    if (!a) return false;
    if (a.itemSize === 3 && a.array instanceof Float32Array && !a.normalized) return true;
    const f = new Float32Array(a.count * 3);
    for (let i = 0; i < a.count; i++) {
      f[i * 3] = a.getX(i); f[i * 3 + 1] = a.getY(i); f[i * 3 + 2] = a.getZ(i);
    }
    geo.setAttribute('color', new THREE.BufferAttribute(f, 3));
    return true;
  }

  function makeLcd(mount) {
    const c = document.createElement('canvas');
    c.width = 512; c.height = 192;
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    const mat = CY.M.lcd.clone();
    mat.map = tex;
    mat.userData.selfLit = true;
    const lcd = new THREE.Mesh(new THREE.PlaneGeometry(0.138, 0.05), mat);
    lcd.position.set(-0.0105, 0, 0);
    lcd.rotation.set(0, -Math.PI / 2, 0); // 平面 +z → 車體 -x，寬度沿車體 z
    lcd.userData.noMerge = true;
    mount.add(lcd);
    CY.anim.lcd = { canvas: c, tex, mat };
  }

  function adopt(scene) {
    const M = CY.M;
    const root = scene.getObjectByName('scooter') || scene;
    const missing = new Set();
    const junk = new Set();
    root.traverse((o) => {
      if (!o.isMesh) return;
      const src = o.material;
      const name = String(src.name || '').replace(/\.\d+$/, '');
      let m = M[name];
      if (!m) { missing.add(name); m = M.grey; }
      if (aoAttr(o.geometry)) m = withAO(m);
      if (o.userData.ds || (o.parent && o.parent.userData.ds)) m = doubleSided(m);
      o.material = m;
      junk.add(src);
    });
    junk.forEach((m) => m.dispose());
    if (missing.size) console.warn('模型裡有遊戲沒有的材質：', [...missing].join(', '));
    // 會動的節點
    const A = CY.anim;
    A.valves = [];
    root.traverse((o) => {
      const u = o.userData;
      if (!u || !u.anim) return;
      u.keep = true;
      switch (u.anim) {
        case 'valve': A.valves.push({ g: o, base: o.position.clone(), dir: vec(u.dir).normalize(), type: u.vtype }); break;
        case 'headCenter': A.headCenter = o.position.clone(); A.headDir = vec(u.dir).normalize(); break;
        case 'exhaustTip': A.exhaustTip = o.position.clone(); A.exhaustDir = vec(u.dir).normalize(); break;
        case 'lcdMount': makeLcd(o); break;
        default: A[u.anim] = o;
      }
    });
    const parts = {};
    root.children.slice().forEach((ch) => { parts[ch.name] = ch; });
    return parts;
  }

  L.load = async (timeoutMs) => {
    const lib = CY.lib || {};
    if (!lib.GLTFLoader) throw new Error('GLTFLoader 沒有載入');
    const work = (async () => {
      const buf = await L.prefetch();
      const loader = new lib.GLTFLoader();
      let draco = null;
      if (lib.DRACOLoader) {
        draco = new lib.DRACOLoader();
        draco.setDecoderPath(DRACO_PATH);
        loader.setDRACOLoader(draco);
      }
      try {
        return await new Promise((resolve, reject) => loader.parse(buf, '', resolve, reject));
      } finally {
        if (draco) draco.dispose();
      }
    })();
    const gltf = await Promise.race([
      work,
      new Promise((_, reject) => setTimeout(() => reject(new Error('模型載入逾時')), timeoutMs || 20000)),
    ]);
    L.parts = adopt(gltf.scene);
    L.source = 'blender';
    return L.parts;
  };

  // scooter.js 取用某個零件（取走後就從清單移除）
  L.take = (id) => {
    if (!L.parts || !L.parts[id]) return null;
    const g = L.parts[id];
    delete L.parts[id];
    if (g.parent) g.parent.remove(g);
    return g;
  };
})();

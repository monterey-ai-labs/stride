import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

export const { lerp: mix, clamp } = T.MathUtils
export const ease = (a, b, x) => T.MathUtils.smoothstep(x, a, b)

let shadowMap
function softShadow(parent, w, d, alpha) {
  if (!shadowMap) {
    const map = document.createElement('canvas')
    map.width = map.height = 192
    const ctx = map.getContext('2d')
    const gradient = ctx.createRadialGradient(96, 96, 0, 96, 96, 96)
    for (const [at, value] of [
      [0, 1],
      [0.25, 0.78],
      [0.5, 0.36],
      [0.76, 0.08],
      [1, 0],
    ])
      gradient.addColorStop(at, 'rgba(14,19,31,' + value + ')')
    ctx.fillStyle = gradient
    ctx.fillRect(0, 0, 192, 192)
    shadowMap = new T.CanvasTexture(map)
  }
  const s = new T.Mesh(
    new T.PlaneGeometry(w, d),
    new T.MeshBasicMaterial({ map: shadowMap, transparent: true, opacity: alpha, depthWrite: false }),
  )
  s.rotation.x = -Math.PI / 2
  parent.add(s)
  return s
}

export function launch({ id, make, cameraPosition, center, baseHeight, fullWidth, shadowSpan }) {
  const canvas = document.querySelector('canvas')
  const buttons = [...document.querySelectorAll('[data-mode]')]
  const nav = document.querySelector('nav')
  const reset = document.querySelector('[data-home]')
  const reduce = matchMedia('(prefers-reduced-motion: reduce)')
  let mode = reduce.matches ? 'Stand' : buttons[0].dataset.mode
  let renderer
  function activate(name) {
    mode = name
    for (const b of buttons) b.setAttribute('aria-pressed', String(name === b.dataset.mode))
    if (!renderer)
      document.body.style.backgroundImage = 'url("./' + id + '-' + mode.toLowerCase() + '.webp")'
  }
  for (const button of buttons) button.addEventListener('click', () => activate(button.dataset.mode))
  // Request one WebGL context per card. Browsers without one still have every pose.
  const context = canvas.getContext('webgl2', {
    antialias: true,
    alpha: true,
    powerPreference: 'low-power',
  })
  if (context) renderer = new T.WebGLRenderer({ canvas, context, antialias: true, alpha: true })
  activate(mode)
  if (!renderer) {
    canvas.setAttribute('aria-label', '3D rendering, rotation requires WebGL')
    canvas.style.cursor = 'default'
    canvas.tabIndex = -1
    return
  }
  let visible = true,
    dirty = true,
    time = 0,
    zoom = 1
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.toneMappingExposure = 0.98
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = context.getExtension('EXT_color_buffer_float')
    ? T.VSMShadowMap
    : T.PCFSoftShadowMap
  const scene = new T.Scene()
  const generator = new T.PMREMGenerator(renderer)
  const room = new RoomEnvironment(renderer)
  scene.environment = generator.fromScene(room, 0.04).texture
  room.dispose()
  generator.dispose()
  const sun = new T.DirectionalLight(0xfff7ea, 1.55)
  sun.position.set(-280, 530, 290)
  sun.castShadow = true
  sun.shadow.mapSize.set(512, 512)
  sun.shadow.radius = 11
  sun.shadow.blurSamples = 10
  Object.assign(sun.shadow.camera, { near: 40, far: 1240, left: -255, right: 255, top: 335, bottom: -205 })
  sun.shadow.bias = -0.00022
  sun.shadow.normalBias = 0.27
  scene.add(sun)
  const rim = new T.DirectionalLight(0xddecff, 1.72)
  rim.position.set(230, 280, -370)
  scene.add(rim, new T.HemisphereLight(0xe5f1ff, 0xe4dfd5, 0.67))
  const ground = new T.Mesh(
    new T.PlaneGeometry(3000, 3000),
    new T.ShadowMaterial({ opacity: 0.135, color: 0x141b29 }),
  )
  ground.receiveShadow = true
  ground.customDepthMaterial = new T.MeshDepthMaterial({ depthWrite: false, colorWrite: false })
  ground.rotation.x = -Math.PI / 2
  scene.add(ground)
  const shadow = softShadow(scene, ...shadowSpan, 0.28)
  const shadowOnFoot = (joint, w, d, offset) => {
    const patch = softShadow(scene, w, d, 0.58)
    const p = new T.Vector3()
    return (alpha = 1) => {
      joint.getWorldPosition(p)
      patch.position.set(p.x, 0.03, p.z)
      patch.material.opacity = alpha * 0.58 * clamp(1 - (p.y - offset) / 11, 0, 1)
    }
  }
  const { root, pose } = make({ scene, shadow, shadowOnFoot })
  root.scale.setScalar(1)
  scene.add(root)
  const fov = id === 'stride' ? 18 : 26
  const focus = 0.5 / Math.tan((fov * Math.PI) / 360)
  const camera = new T.PerspectiveCamera(fov, 1, 2, 4400)
  const controls = new OrbitControls(camera, canvas)
  // Leave vertical swipes to the surrounding feed.
  canvas.style.touchAction = 'pan-y'
  controls.enablePan = false
  controls.enableDamping = true
  controls.dampingFactor = 0.13
  controls.enableZoom = false
  controls.maxPolarAngle = Math.PI * 0.85
  controls.minPolarAngle = 0.035
  const orientation = new T.Vector3(...cameraPosition).normalize()
  let frameHeight = baseHeight,
    y = center,
    z = 0
  function home() {
    controls.target.set(0, y, 0)
    camera.position
      .copy(orientation)
      .multiplyScalar(frameHeight * focus)
      .add(controls.target)
    zoom = 1
    controls.update()
    reset.hidden = true
    dirty = true
  }
  home()
  function size() {
    const width = innerWidth,
      height = innerHeight
    if (!width || !height) return
    const compact = width <= 450
    const bottom = nav.getBoundingClientRect().height + (compact ? 6 : 10)
    renderer.setPixelRatio(
      Math.min(compact ? 2.4 : 2, Math.max(compact ? 1.6 : 1, window.devicePixelRatio)),
    )
    renderer.setSize(width, height, false)
    camera.aspect = width / height
    frameHeight = Math.max((baseHeight * height) / (height - bottom), fullWidth / camera.aspect)
    camera.setViewOffset(width, height, 0, bottom / 2, width, height)
    camera.updateProjectionMatrix()
    dirty = true
  }
  size()
  window.addEventListener('resize', size)
  reset.onclick = home
  canvas.addEventListener('dblclick', home)
  controls.addEventListener('change', () => {
    dirty = true
  })
  controls.addEventListener('start', () => {
    reset.hidden = false
  })
  canvas.addEventListener(
    'wheel',
    (e) => {
      if (!e.ctrlKey && !e.metaKey) return
      e.preventDefault()
      zoom = clamp(zoom * Math.exp(-e.deltaY * 0.01), 0.72, 2.45)
      dirty = true
      reset.hidden = false
    },
    { passive: false },
  )
  canvas.addEventListener('keydown', (e) => {
    const dir = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -1, ArrowDown: 1 }[e.key]
    if (!dir && e.key !== 'Home') return
    e.preventDefault()
    if (e.key === 'Home') {
      home()
      return
    }
    const sphere = new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target))
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') sphere.theta += dir * 0.15
    else sphere.phi += dir * 0.15
    camera.position.setFromSpherical(sphere).add(controls.target)
    reset.hidden = false
    dirty = true
  })
  const weights = Object.fromEntries(buttons.map((b) => [b.dataset.mode, Number(b.dataset.mode === mode)]))
  const delta = new T.Vector3()
  const snapshot = new URLSearchParams(location.search).has('poster')
  let last = 0,
    previousMode = mode,
    transition = 1,
    start = { ...weights }
  function animate(now) {
    requestAnimationFrame(animate)
    if (!visible || document.hidden) {
      last = now
      return
    }
    if (!dirty && innerWidth < 465 && now - last < 30) return
    const dt = Math.min(0.08, Math.max(0, (now - last) / 1000))
    last = now
    if (mode !== previousMode) {
      start = { ...weights }
      previousMode = mode
      transition = reduce.matches ? 1 : 0
      dirty = true
    }
    const changing = transition < 1
    transition = Math.min(1, transition + dt * (id === 'stride' ? 1.35 : 2))
    for (const key of Object.keys(weights))
      weights[key] = mix(start[key], +(mode === key), ease(0, 1, transition))
    const running =
      !snapshot && ((mode !== 'Stand' && mode !== 'Folded') || (id === 'pico' && !reduce.matches))
    if (running || transition < 1) time += dt
    if (running || changing || dirty) {
      const shape = pose(snapshot ? 0.27 : time, weights, reduce.matches)
      y = shape.y
      z = shape.z ?? 0
      // Reserve room for the projecting feet and rotor tips when viewed from overhead.
      const tilt = Math.abs(Math.cos(controls.getPolarAngle()))
      const room = id === 'stride' ? 1 + 0.43 * ease(0.56, 0.98, tilt) : 1
      const distance = (frameHeight * focus * (shape.scale ?? 1) * room) / zoom
      delta.copy(camera.position).sub(controls.target).setLength(distance)
      controls.target.set(0, y, z)
      camera.position.copy(controls.target).add(delta)
      dirty = false
      controls.update()
      renderer.render(scene, camera)
      if (!document.body.hasAttribute('data-ready')) document.body.dataset.ready = 'true'
      if (transition === 1 && document.body.dataset.mode !== mode) document.body.dataset.mode = mode
    }
  }
  requestAnimationFrame(animate)
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting
    dirty = true
  }).observe(canvas)
  canvas.addEventListener('webglcontextrestored', () => {
    dirty = true
  })
}

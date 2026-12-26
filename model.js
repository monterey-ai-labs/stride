import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'

const pi = Math.PI
const deg = pi / 180
const materials = {}
function mat(name, color, metalness = 0.5, roughness = 0.33, extra = {}) {
  const m = new T.MeshStandardMaterial({ name, color, metalness, roughness, ...extra })
  materials[name] = m
  return m
}
const pearl = mat('Vapor titanium', 0xc4c3be, 0.67, 0.29)
const light = mat('Palladium', 0xecece7, 0.6, 0.26)
const gun = mat('Brushed tungsten', 0x494b50, 0.8, 0.28)
const deep = mat('Graphite', 0x25292d, 0.48, 0.32)
const black = mat('Carbon', 0x14171a, 0.24, 0.38)
const glass = mat('Black sapphire', 0x06090e, 0.2, 0.11)
const dark = mat('Night optical coating', 0x171e3b, 0.57, 0.13)
const rubber = mat('Elastomer', 0x17191a, 0.07, 0.78)
const orange = mat('Signal orange', 0xf35312, 0.17, 0.31)
const bright = mat('Status', 0xcce2ec, 0.1, 0.31, { emissive: 0xcaeeff, emissiveIntensity: 1.6 })
const go = mat('Navigation', 0x39efac, 0.1, 0.25, { emissive: 0x3af996, emissiveIntensity: 1.8 })
const stop = mat('Aft lamp', 0xff4937, 0.1, 0.25, { emissive: 0xff2312, emissiveIntensity: 2.2 })
const cache = new Map()
function geom(key, create) {
  const k = key.join('|')
  if (!cache.has(k)) cache.set(k, create())
  return cache.get(k)
}
function child(parent, obj, name, x = 0, y = 0, z = 0) {
  obj.name = name
  obj.position.set(x, y, z)
  parent.add(obj)
  return obj
}
const joint = (p, n, x, y, z) => child(p, new T.Group(), n, x, y, z)
function mesh(p, g, m, x, y, z, n = m.name) {
  const obj = child(p, new T.Mesh(g, m), n, x, y, z)
  obj.castShadow = true
  obj.receiveShadow = true
  return obj
}
function box(p, m, w, h, d, x, y, z, r = 0, n) {
  return mesh(
    p,
    geom(['b', w, h, d, r], () => (r ? new RoundedBoxGeometry(w, h, d, 2, r) : new T.BoxGeometry(w, h, d))),
    m,
    x,
    y,
    z,
    n,
  )
}
function rounded(w, h, r) {
  const s = new T.Shape(),
    l = -w / 2,
    b = -h / 2
  s.moveTo(l + r, b)
  s.lineTo(-l - r, b)
  s.absarc(-l - r, b + r, r, -pi / 2, 0)
  s.lineTo(-l, -b - r)
  s.absarc(-l - r, -b - r, r, 0, pi / 2)
  s.lineTo(l + r, -b)
  s.absarc(l + r, -b - r, r, pi / 2, pi)
  s.lineTo(l, b + r)
  s.absarc(l + r, b + r, r, pi, pi * 1.5)
  s.closePath()
  return s
}
// All round plates are centered in the XZ plane. The radius and thickness
// are the final dimensions following the tiny machined edge bevel.
function plate(p, m, w, h, d, r, x, y, z, bev = 0.25, n) {
  const g = geom(['p', w, h, d, r, bev], () => {
    const a = new T.ExtrudeGeometry(rounded(w - 2 * bev, d - 2 * bev, r - bev), {
      depth: h - 2 * bev,
      bevelSegments: 3,
      bevelThickness: bev,
      bevelSize: bev,
      curveSegments: 8,
    })
    return a.translate(0, 0, -(h - 2 * bev) / 2).rotateX(-pi / 2)
  })
  return mesh(p, g, m, x, y, z, n)
}
function cyl(p, m, r, h, x, y, z, axis = 'y', segments = 40, r2 = r, n) {
  const g = geom(['c', r, r2, h, segments, axis], () => {
    const c = new T.CylinderGeometry(r, r2, h, segments)
    return axis === 'z' ? c.rotateX(pi / 2) : axis === 'x' ? c.rotateZ(-pi / 2) : c
  })
  return mesh(p, g, m, x, y, z, n)
}
function screen() {
  const c = document.createElement('canvas')
  c.width = 954
  c.height = 2048
  const ctx = c.getContext('2d')
  ctx.scale(c.width / 430, c.height / 926)
  const bg = ctx.createLinearGradient(0, 0, 250, 926)
  bg.addColorStop(0, '#081227')
  bg.addColorStop(0.46, '#122e69')
  bg.addColorStop(1, '#030818')
  ctx.fillStyle = bg
  ctx.fillRect(0, 0, 430, 926)
  for (const [x, y, r, h, rot, colors] of [
    [430, 485, 506, 197, -0.85, ['#253c91', '#5588ea', '#aecbff', '#000c39', '#0d1648']],
    [73, 668, 531, 158, -0.87, ['#070e26', '#081962', '#5282fc', '#122267', '#091346']],
    [397, 871, 519, 256, -1.03, ['#020523', '#274cce', '#c5eafa', '#153bbb', '#030622']],
    [441, 935, 418, 170, -0.92, ['#2059d7', '#416dff', '#2a38a9', '#08172a', '#060e24']],
  ]) {
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(r, h)
    const grad = ctx.createRadialGradient(0.02, 0.37, 0.06, 0.02, 0.07, 1.08)
    colors.forEach((col, i) => grad.addColorStop([0, 0.59, 0.833, 0.85, 1][i], col))
    ctx.fillStyle = grad
    ctx.beginPath()
    ctx.arc(0, 0, 1, 0, 2 * pi)
    ctx.fill()
    ctx.restore()
  }
  ctx.fillStyle = '#f3f6ff'
  ctx.textAlign = 'center'
  ctx.font = '500 20px -apple-system,Arial'
  ctx.fillText('Thursday, June 18', 215, 101)
  ctx.font = '600 99px -apple-system,Arial'
  ctx.letterSpacing = '-4px'
  ctx.fillText('9:41', 215, 191)
  ctx.fillStyle = '#d9e7ff'
  ctx.font = '600 15px Arial'
  ctx.textAlign = 'left'
  ctx.letterSpacing = '0px'
  ctx.fillText('5G', 340, 31)
  for (let i = 0; i < 4; i++) ctx.fillRect(312 + i * 5, 31 - (i + 1) * 3, 3.5, (i + 1) * 3)
  ctx.fillRect(369, 20, 23, 11)
  ctx.fillRect(393, 23, 2, 5)
  ctx.fillStyle = '#f7f8fc'
  ctx.beginPath()
  ctx.roundRect(141, 907, 148, 5, 3)
  ctx.fill()
  for (const x of [60, 370]) {
    ctx.fillStyle = '#141827aa'
    ctx.beginPath()
    ctx.arc(x, 843, 25, 0, pi * 2)
    ctx.fill()
  }
  ctx.fillStyle = '#fdfaff'
  ctx.fillRect(57, 839, 6, 13)
  ctx.fillRect(54, 834, 12, 5)
  ctx.beginPath()
  ctx.roundRect(358, 836, 24, 15, 3)
  ctx.fill()
  ctx.fillRect(365, 833, 10, 4)
  ctx.fillStyle = '#37394c'
  ctx.beginPath()
  ctx.arc(370, 843, 5, 0, pi * 2)
  ctx.fill()
  const tex = new T.CanvasTexture(c)
  tex.colorSpace = T.SRGBColorSpace
  tex.anisotropy = 8
  return tex
}
function phone(p, face = false) {
  plate(p, gun, 81, 11.5, 164, 15, 0, -0.45, 0, 0.82, 'Bumper')
  plate(p, deep, 79.9, 10.9, 162.9, 14.4, 0, -0.09, 0, 0.8)
  plate(p, pearl, 76.73, 8.25, 159.86, 13.5, 0, 0, 0, 0.73, 'Titanium chassis')
  plate(p, glass, 76.15, 1.1, 159.48, 13.25, 0, 4.84, 0, 0.42, 'Glass')
  const g = new T.ShapeGeometry(rounded(72.45, 155.72, 11.35), 12)
  const uv = g.getAttribute('uv')
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 72.45 + 0.5, uv.getY(i) / 155.72 + 0.5)
  const tex = face ? null : screen()
  const panel = face
    ? mat('OLED', 0x071121, 0.03, 0.24, { emissive: 0x081322, emissiveIntensity: 0.23 })
    : mat('OLED', 0x969696, 0.05, 0.23, {
        map: tex,
        emissiveMap: tex,
        emissive: 0xffffff,
        emissiveIntensity: 0.48,
        envMapIntensity: 0.21,
      })
  mesh(p, g.rotateX(-pi / 2), panel, 0, 5.412, 0, 'Display')
  plate(p, glass, 21.4, 0.14, 6.1, 3, 0, 5.5, -73, 0.04, 'Island')
  cyl(p, dark, 1.45, 0.06, 7.55, 5.59, -73)
  box(p, black, 15, 0.35, 0.45, 0, 5.26, -79, 0.17)
  for (const x of [-1, 1]) {
    for (const z of [-56, 56]) box(p, black, 0.38, 8, 1.52, x * 40.43, 0.04, z, 0.15)
    for (let j = 0; j < 6; j++) cyl(p, black, 0.74, 0.6, x * (10.4 + j * 2.35), -0.56, 81.92, 'z', 16)
  }
  box(p, black, 12, 4, 0.6, 0, -0.55, 82, 1.8)
  box(p, pearl, 8, 0.62, 0.8, 0, -0.55, 82, 0.25)
  for (const [s, z, len, m] of [
    [1, -22, 16, pearl],
    [-1, -49, 7, orange],
    [-1, -31, 12, pearl],
    [-1, -15, 12, pearl],
  ]) {
    box(p, black, 0.65, 4.1, len + 1, s * 40.56, 0.3, z, 1)
    box(p, m, 0.94, 3, len, s * 40.9, 0.3, z, 0.8)
  }
  plate(p, deep, 37, 2, 39, 10, 18.4, -6.6, -57, 0.8, 'Camera platform')
  for (const [x, z] of [
    [26, -66],
    [26, -48],
    [10, -57],
  ]) {
    cyl(p, pearl, 8.1, 2.4, x, -9, z)
    cyl(p, gun, 7.7, 1.1, x, -10.3, z)
    cyl(p, glass, 7.25, 0.56, x, -11, z)
    cyl(p, dark, 4.8, 0.36, x, -11.39, z)
    cyl(p, glass, 3.6, 0.14, x, -11.61, z)
    cyl(p, dark, 2.4, 0.07, x, -11.76, z)
  }
  cyl(p, light, 2.6, 1, 10, -8.8, -70)
  cyl(p, glass, 2.8, 1, 10, -8.8, -44)
}
function walker(p) {
  plate(p, black, 56, 14.6, 65, 10, 0, -13.5, 0, 0.9, 'Walking pack')
  plate(p, gun, 54, 2, 65, 7, 0, -21.2, 0, 0.8)
  for (let i = -4; i <= 4; i++) box(p, black, 1, 0.8, 33, i * 3, -22.3, 4, 0.34)
  for (const x of [-1, 1])
    for (const z of [-1, 1]) {
      box(p, deep, 15, 8, 24, 24 * x, -16.9, 43 * z, 1.9)
      cyl(p, gun, 2.6, 1.9, 25 * x, -22, 24 * z, 'y', 6)
      cyl(p, gun, 8.4, 11.6, 39 * x, -13, 51 * z)
      cyl(p, black, 7.7, 1.2, 39 * x, -6.9, 51 * z)
      cyl(p, pearl, 6.2, 0.95, 39 * x, -6.2, 51 * z)
      cyl(p, gun, 2.4, 0.4, 39 * x, -5.66, 51 * z, 'y', 6)
    }
}
const carbon = mat('Forged carbon', 0x282c32, 0.52, 0.34)
const copper = mat('Copper', 0xbd672f, 0.84, 0.23)
const rotorR = Math.hypot(96, 73)
function prop(m, b, e, handedness) {
  // Vary chord, sweep and pitch over the radius, with a closed airfoil edge.
  return geom(['blade', b, e, handedness], () => {
    const v = [],
      idx = [],
      seg = 20,
      count = 20
    for (let i = 0; i <= count; i++) {
      let r = b + ((e - b) * i) / count,
        t = r / 63.5
      let chord = 5 + 11 * Math.sin(Math.pow(t, 0.84) * pi) ** 0.58
      if (t > 0.925) chord *= Math.sqrt(Math.max(0.001, 1 - ((t - 0.925) / 0.075) ** 2))
      const a = (0.48 - 0.33 * t) * handedness
      const center = (0.3 * t + -3 * Math.sin(t * pi) + 5 * t ** 3) * handedness
      for (let j = 0; j < seg; j++) {
        const angle = (j / seg) * 2 * pi
        const z = Math.cos(angle) * chord * 0.5
        const y = (Math.sin(angle) * 0.87 + 0.35 * Math.sin(angle) ** 2) * (1.3 - 0.69 * t)
        v.push(r, Math.cos(a) * y - Math.sin(a) * z, center + Math.cos(a) * z + Math.sin(a) * y)
        if (i) {
          const prev = (i - 1) * seg,
            cur = i * seg,
            k = (j + 1) % seg
          idx.push(prev + j, cur + j, prev + k, prev + k, cur + j, cur + k)
        }
      }
    }
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(v, 3))
    g.setIndex(idx)
    g.computeVertexNormals()
    return g
  })
}
function power(p) {
  plate(p, gun, 70, 3.5, 90, 8, 0, -16, 0, 0.5, 'Detachable bridge')
  plate(p, black, 61, 3, 67, 7, 0, -7.7, 0, 0.7)
  plate(p, deep, 48, 23, 46, 5, 0, -20.7, 0, 0.7, 'Flight stack')
  plate(p, pearl, 48, 2, 75, 5, 0, -33, 0, 0.5)
  for (const sign of [-1, 1]) {
    box(p, orange, 3, 6, 13, sign * 32, -16, 0, 1)
    box(p, deep, 3, 12, 36, sign * 28, -14, 0, 0.7)
    for (let j = -3; j <= 3; j++) box(p, rubber, 1, 1.1, 15, j * 3.1, -21.45, sign * 34, 0.25)
    for (const end of [-1, 1]) cyl(p, gun, 2.6, 1.9, 25 * sign, -18, 24 * end, 'y', 6)
  }
  plate(p, gun, 35, 28.5, 73, 6, 0, -48.25, 0, 1.8, '4S battery')
  plate(p, black, 35.3, 5, 73.25, 6, 0, -60, 0, 0.8)
  for (const sign of [-1, 1]) {
    box(p, black, 36.5, 29, 9, 0, -48, sign * 22, 1)
    box(p, orange, 36.7, 5, 3, 0, -48, sign * 22, 0.6)
    box(p, rubber, 37, 1.5, 10, 0, -63.25, sign * 22, 0.5)
  }
  for (let i = 0; i < 4; i++) box(p, i === 3 ? deep : go, 2.9, 1, 1, -6.28 + i * 4.1, -39, 36.6, 0.33)
}
function wing(p, id, x, z) {
  const m = joint(p, id + '_arm', 29 * x, -25, 35 * z)
  m.rotation.y = -Math.atan2(z * 73, x * 96)
  const r = rotorR
  const side = x * z
  // Airframe: landing rails, titanium clevis, twin carbon spars.
  cyl(m, gun, 9, 10.4, 0, 0, 0)
  cyl(m, black, 8.6, 1.5, 0, -5.6, 0)
  cyl(m, pearl, 5, 0.9, 0, -6.5, 0)
  cyl(m, gun, 3, 0.8, 0, -7, 0, 'y', 6)
  box(m, carbon, r, 6, 12, r / 2, -0.4, 0, 2)
  for (const sign of [-1, 1]) {
    cyl(m, black, 3.35, r - 16, r / 2, 0.2, sign * 5, 'x', 16)
    cyl(m, gun, 1.3, r - 37, r / 2, 2.94, sign * 4.8, 'x', 16)
  }
  box(m, pearl, 26, 10, 18, 15, 0, 0, 2)
  box(m, gun, 17, 10.15, 12, 13, 0, 0, 1)
  box(m, orange, 4, 10.2, 18.2, 22, 0, 0, 1.6)
  box(m, pearl, 18, 8, 17, r - 15, 0, 0, 1.6)
  box(m, black, 3.6, 8.1, 17.3, r - 20, 0, 0, 1.3)
  cyl(m, deep, 16, 7, r, 0, 0)
  cyl(m, pearl, 14, 1.6, r, -3.7, 0)
  cyl(m, z === 1 ? stop : bright, 5, 1.4, r, -5, 0)
  for (const u of [-1, 1])
    for (const w of [-1, 1]) cyl(m, black, 1.8, 1.5, r + u * Math.sqrt(32), -4.4, w * Math.sqrt(32), 'y', 6)
  cyl(m, gun, 12, 17, r, 12, 0)
  cyl(m, pearl, 10, 2, r, 10, 0)
  cyl(m, deep, 13.2, 5, r, 18, 0)
  cyl(m, orange, 13.35, 1.6, r, 21.25, 0)
  cyl(m, black, 12.6, 9, r, 26, 0)
  for (let j = 0; j < 12; j++) {
    const n = joint(m, id + '_winding' + j, r, 0, 0)
    n.rotation.y = (pi * j) / 6
    box(n, copper, 1.6, 6.3, 4, 12.3, 25.3, 0, 0.6)
  }
  cyl(m, gun, 13.75, 9, r, 33.6, 0)
  cyl(m, pearl, 13.5, 1.3, r, 37, 0)
  cyl(m, deep, 8.7, 4.6, r, 40.4, 0, 'y', 40, 13.3)
  cyl(m, gun, 5, 7, r, 42, 0)
  for (let j = 0; j < 10; j++) {
    const n = joint(m, id + '_vent' + j, r, 0, 0)
    n.rotation.y = (pi * j) / 5
    const vent = box(n, black, 4.8, 0.45, 2.25, 9.8, 41.75, 0, 0.2)
    vent.rotation.z = -0.67
  }
  const rotor = joint(m, id + '_rotor', r, 45, 0)
  rotor.rotation.y = side * 0.38
  cyl(rotor, black, 6, 5, 0, 0, 0)
  cyl(rotor, orange, 4, 3.5, 0, 3.1, 0, 'y', 6)
  cyl(rotor, gun, 2, 1.2, 0, 5.2, 0, 'y', 16)
  for (let wing = 0; wing < 3; wing++) {
    const leaf = joint(rotor, id + '_blade' + wing)
    leaf.rotation.y = (2 * pi * wing) / 3
    for (const [m, b, e] of [
      [carbon, 3, 54],
      [pearl, 54, 56],
      [orange, 56, 63.5],
    ])
      mesh(leaf, prop(m, b, e, side), m, 0, 0, 0)
  }
  return { arm: m, rotor }
}
export const corners = [
  ['LF', -1, -1],
  ['RF', 1, -1],
  ['LR', -1, 1],
  ['RR', 1, 1],
]
export function build() {
  const root = new T.Group()
  root.name = 'Stride'
  root.scale.setScalar(0.001)
  const body = joint(root, 'Phone')
  phone(body)
  const walk = joint(body, 'Walker')
  walker(walk)
  const drone = joint(root, 'DroneGroup')
  power(drone)
  const legs = []
  for (const [id, x, z] of corners) {
    const yaw = joint(walk, id + '_yaw', x * 39, -13, z * 51)
    yaw.rotation.y = -Math.atan2(z * 0.65, x)
    const hip = joint(yaw, id + '_hip')
    hip.rotation.z = 24 * deg
    const knee = joint(hip, id + '_knee', 31, 0, 0)
    knee.rotation.z = -101 * deg
    const ankle = joint(knee, id + '_ankle', 39, 0, -x * z * 9)
    ankle.rotation.z = 77 * deg
    const side = -x * z
    box(hip, deep, 21, 15.2, 8, 11, 0, 0, 1.75)
    box(hip, pearl, 29, 11, 8.2, 16, 1.3, 0, 2)
    box(hip, gun, 17, 4, 8.45, 15, 1.2, 0, 1.3)
    box(hip, orange, 7, 1.7, 8.65, 12, 1.2, 0, 0.62)
    for (const sign of [-1, 1]) {
      cyl(hip, black, 8.5, 1.8, 0, 0, sign * 4.4, 'z')
      cyl(hip, pearl, 7.8, 1.4, 0, 0, sign * 5.4, 'z')
      cyl(hip, gun, 5.8, 1.1, 0, 0, sign * 6.4, 'z')
      cyl(hip, orange, 3.45, 0.6, 0, 0, sign * 6.98, 'z')
      cyl(hip, deep, 2.25, 0.65, 0, 0, sign * 7.08, 'z', 6)
    }
    cyl(hip, gun, 6.9, 8, 31, 0, 0, 'z')
    cyl(knee, black, 7.2, 10, 0, 0, side * 5, 'z')
    cyl(knee, pearl, 6.8, 8, 0, 0, side * 9, 'z')
    for (const sign of [-1, 1]) {
      const zz = sign === side ? side * 13.15 : sign * 4.15
      cyl(knee, black, 5.3, 0.7, 0, 0, zz, 'z')
      cyl(knee, light, 4.3, 0.8, 0, 0, zz + sign * 0.2, 'z')
      cyl(knee, deep, 2.3, 0.9, 0, 0, zz + sign * 0.3, 'z', 6)
    }
    box(knee, deep, 19, 12, 7.6, 9, 0, side * 9, 1.8)
    box(knee, pearl, 13, 10.4, 7.8, 9, 0, side * 9, 1.6)
    box(knee, gun, 9, 4, 8, 10, 0, side * 9, 1)
    box(knee, black, 24, 5.8, 5.6, 26, 0, side * 9, 1)
    box(knee, light, 18, 2.9, 6.1, 26, 0.3, side * 9, 1)
    box(knee, orange, 2.4, 5.9, 5.9, 32, 0, side * 9, 0.73)
    cyl(ankle, gun, 3.85, 7, 0, 0, 0, 'z')
    cyl(ankle, light, 2, 7.4, 0, 0, 0, 'z', 6)
    box(ankle, rubber, 12, 4, 8, 1, -3, 0, 1.9, id + '_tip')
    const { arm, rotor } = wing(drone, id, x, z)
    legs.push({ id, x, z, yaw, hip, knee, ankle, arm, rotor })
  }
  return { root, drone, body, legs, walk }
}


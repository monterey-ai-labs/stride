import { build } from './model.js'
import { launch, ease, mix, clamp } from './studio.js'

const { PI, cos, sin, sqrt, atan2, acos } = Math
const strideHeight = 18 + 39 * sin((77 * PI) / 180) - 31 * sin((24 * PI) / 180)
const reach = 31 * cos((24 * PI) / 180) + 39 * cos((77 * PI) / 180)
const nearAngle = (a, b) => a + atan2(sin(b - a), cos(b - a))
function make({ shadow, shadowOnFoot }) {
  const { root, drone, walk, legs } = build()
  for (const leg of legs) leg.contact = shadowOnFoot(leg.ankle, 32, 33, 5)
  function pose(t, { Fly, Walk, Folded }) {
    const flight = ease(0.3, 1, Fly)
    const fold = clamp(Folded + ease(0, 0.35, Fly), 0, 1)
    const step = t * 1.19
    const height = strideHeight + 0.9 * Walk * cos(4 * PI * step)
    walk.visible = Fly < 0.35
    drone.visible = !walk.visible
    root.position.y =
      mix(mix(height, 22.95, fold), 64, ease(0.12, 0.35, Fly)) +
      (27 + 3 * sin(3 * t)) * ease(0.35, 0.89, Fly)
    root.rotation.x = flight * 0.045 * sin(2.8 * t)
    root.rotation.z = flight * 0.054 * cos(2.3 * t)
    shadow.material.opacity = mix(0.23, 0.5, fold) * (1 - 0.64 * flight)
    shadow.scale.set(1 + flight, 1, 1)
    for (const { x, z, yaw, hip, knee, ankle, arm, rotor, contact } of legs) {
      const baseline = -atan2(z * 0.65, x)
      const offset = -x * z * 9
      const phase = (step + (x * z > 0 ? 0 : 0.5)) % 1
      const u = clamp((phase - 0.58) / 0.42, 0, 1)
      const stride = phase < 0.58 ? -10 + (20 * phase) / 0.58 : 10 * cos(PI * u)
      // Solve the two-link chain to hold the offset foot flat throughout a step.
      const dx = cos(baseline) * reach + sin(baseline) * offset
      const dz = -sin(baseline) * reach + cos(baseline) * offset + Walk * stride
      const v = 18 - height + 7.3 * Walk * sin(PI * u) ** 2
      const r = sqrt(dx * dx + dz * dz - offset * offset)
      const k = -acos(clamp((v * v + r * r - 31 * 31 - 39 * 39) / (2 * 31 * 39), -1, 1))
      const h = atan2(v, r) - atan2(39 * sin(k), 31 + 39 * cos(k))
      const heading = nearAngle(baseline, atan2(offset, r) - atan2(dz, dx))
      yaw.rotation.y = mix(heading, nearAngle(baseline, (z * PI) / 2), ease(0.36, 1, fold))
      hip.rotation.z = mix(h, 0, fold)
      knee.rotation.z = mix(k, -PI, ease(0, 0.76, fold))
      ankle.rotation.z = -hip.rotation.z - knee.rotation.z
      contact((1 - fold) * Number(walk.visible))
      arm.rotation.y = mix(-atan2(z * 119, x * 16), -atan2(z * 73, x * 96), ease(0.35, 0.76, Fly))
      rotor.visible = Fly > 0.76
      rotor.rotation.y = x * z * (0.38 + t * 4.1)
    }
    return {
      y: mix(mix(15, 12, fold), 80, flight),
      scale: mix(mix(1, 0.86, fold), 1.89, ease(0.18, 0.82, Fly)),
    }
  }
  return { root, pose }
}
launch({
  id: 'stride',
  make,
  cameraPosition: [1, 0.91, 1.15],
  center: 15,
  baseHeight: 177,
  fullWidth: 264,
  shadowSpan: [173, 237],
})

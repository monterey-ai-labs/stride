// Run with node tools/stride/check.mjs. Millimetres, gram-force, volts, amperes and USD.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const { parts } = JSON.parse(readFileSync(new URL('../../src/stride-parts.json', import.meta.url)))
const sum = (rows, field) => rows.reduce((total, row) => total + row[field], 0)
const group = name => parts.filter(row => row.section === name)
for (const p of parts) {
  assert.ok(p.qty > 0 && Number.isSafeInteger(p.qty) && Number.isSafeInteger(p.cents) && p.cents > 0 && p.grams > 0)
  assert.ok(p.source ? new URL(p.source).protocol === 'https:' : p.estimate)
  assert.ok(['Case','Legs','Flight'].includes(p.section))
}
const fixed = 221 + sum(group('Case'), 'grams')
const walk = fixed + sum(group('Legs'), 'grams')
const flight = fixed + sum(group('Flight'), 'grams')
const g = 9.80665
const [a,b] = [31,39]
const h = 67
const z = 8
const d = Math.hypot(h,z)
const along = (b*b - a*a + d*d)/(2*d)
const kneeLever = (z*along + h*Math.sqrt(b*b-along*along))/d
const loadN = 0.55 * walk*g/1000
const clearance = Math.hypot(125-81/2,108-164/2)-127/2
const thrust = 4*500*0.75
const hubPower = 4*8.9*16.8
const energyWh = 14.8*1.3*0.75
const boomLoad = 500*g/1000
const beam = width => {
  const inertia = width*4**3/12
  const moment = boomLoad*120.6
  return { width, inertia, stressMPa: moment*2/inertia, deflectionMm: boomLoad*120.6**3/(3*32000*inertia) }
}
assert.equal(sum(parts,'cents'),91873)
assert.ok(Math.abs(walk-414.7)<0.01 && Math.abs(flight-778.2)<0.01)
assert.ok(clearance > 0 && d < a+b && loadN*kneeLever/10 < 4)
assert.ok(thrust/flight > 1.8)
console.log({
  USD: sum(parts,'cents')/100, walk, flight, kneeLever, loadN,
  hipNcm: loadN*z/10, kneeNcm: loadN*kneeLever/10,
  diagonal: 2*Math.hypot(125,108), clearance,
  thrust, ratio: thrust/flight, ratioPlus10: thrust/(flight*1.1),
  maxPayloadAt1p8: thrust/1.8 - (flight-221),
  hubPower, transientPackA: hubPower/13.2,
  energyWh, hoverMinutesAt300W: 60*energyWh/300, hoverMinutesAt400W: 60*energyWh/400,
  boom: [beam(14),beam(3.8)]
})

import { expect, test } from 'vitest'
import example from '../examples/heat-pump.json'
import { focusOf, stepFocus } from './focus'
import { Diagram } from './schema'

const doc = Diagram.parse(example)

test('nothing selected means no focus', () => {
  expect(focusOf(doc, null)).toBeNull()
})

test('a part focuses its pipes, their fittings and the parts at the other ends', () => {
  const f = focusOf(doc, { kind: 'node', id: 'pc0' })!
  expect([...f].sort()).toEqual(['heater', 'm1', 'outdoor', 'pc0', 'prim1', 'prim2'])
})

test('a pipe focuses its ends and fittings', () => {
  expect([...focusOf(doc, { kind: 'edge', id: 'cold' })!].sort()).toEqual(['cold', 'm4', 'main', 'tank'])
})

test('a fitting focuses itself, its pipe and the pipe ends', () => {
  expect([...focusOf(doc, { kind: 'marker', id: 'm4', edgeId: 'cold' })!].sort()).toEqual(['cold', 'm4', 'main', 'tank'])
})

test('a step highlights pipes between listed parts and the ends of listed pipes', () => {
  expect([...stepFocus(doc, ['pc1', 'radiators', 'cold'])].sort()).toEqual(['cold', 'heat2', 'm4', 'main', 'pc1', 'radiators', 'tank'])
})

test('highlighting passes through a junction', () => {
  expect([...focusOf(doc, { kind: 'edge', id: 'dhwret' })!].sort()).toEqual(['buffer', 'bufret', 'dhwret', 'jret', 'm2', 'outdoor', 'ret', 'tank'])
})

test('a step treats a junction between two listed parts as listed', () => {
  const f = stepFocus(doc, ['buffer', 'outdoor'])
  expect(['bufret', 'jret', 'ret'].every((id) => f.has(id))).toBe(true)
  expect(f.has('dhwret')).toBe(false)
})

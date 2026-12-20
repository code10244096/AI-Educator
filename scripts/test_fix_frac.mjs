import { fixSplitFractions, cleanTex } from '../frontend/src/utils/mathText.js'

const BS = String.fromCharCode(92)
const f = (s) => s.replaceAll('§', BS)

const cases = [
  [f('§frac{2005§times 2006},{2007§times 2008}'), f('§frac{2005§times 2006}{2007§times 2008}')],
  [f('§frac{{{x}^{2}}},{4}'), f('§frac{{{x}^{2}}}{4}')],
  [f('§dfrac{a},{b}'), f('§dfrac{a}{b}')],
  [f('§left({§frac{§pi},{?}}') , null], // 占位不用
  [f('§frac{7},{16}'), f('§frac{7}{16}')],
  [f('§frac{1},{2},{{x}^{2}}yz'), f('§frac{1}{2},{{x}^{2}}yz')],
  [f('§frac{a}{b}'), f('§frac{a}{b}')],
  [f('x+y'), 'x+y'],
]

let ok = true
for (const [inp, exp] of cases) {
  if (exp === null) continue
  const got = fixSplitFractions(inp)
  const pass = got === exp
  ok = ok && pass
  console.log(pass ? 'PASS' : 'FAIL', JSON.stringify(got), pass ? '' : ('expected ' + JSON.stringify(exp)))
}
console.log(ok ? 'fixSplitFractions ALL PASS' : 'FAILED')

// 合法逗号不误伤：\left({\frac{\pi}{3}},{\frac{5\pi}{6}}\right)
const legit = f('§alpha§in§left({§frac{§pi}{3}},{§frac{5§pi}{6}}§right)')
console.log('legit unchanged:', fixSplitFractions(legit) === legit)

// cleanTex 端到端
const e2e = cleanTex(f('$$§frac{2},{3}§textless{}§frac{5},{n}$$'))
console.log('cleanTex e2e:', JSON.stringify(e2e))

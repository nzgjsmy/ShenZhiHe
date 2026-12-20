# -*- coding: utf-8 -*-
"""把物理 LQ 題解裡的 LaTeX 命令換成 mdLite（site/template.html 的 tex2html）真正支援的寫法。
支援：\frac{}{} \text{} \mathrm{} \ce{} \left \right \, \; \  與 TEX_SYM 表中的符號、^ _。
其餘一律轉成 Unicode。"""
import re

MAP = {
    'Rightarrow':'⇒','Leftarrow':'⇐','Leftrightarrow':'⇔','leftrightarrow':'↔','implies':'⇒','iff':'⇔','mapsto':'↦',
    'propto':'∝','simeq':'≃','sim':'∼','approx':'≈','equiv':'≡',
    'phi':'φ','varphi':'φ','Phi':'Φ','varepsilon':'ε','epsilon':'ε',
    'eta':'η','tau':'τ','nu':'ν','kappa':'κ','chi':'χ','psi':'ψ','zeta':'ζ','xi':'ξ','iota':'ι','upsilon':'υ',
    'alpha':'α','beta':'β','gamma':'γ','delta':'δ','Delta':'Δ','theta':'θ','lambda':'λ','mu':'μ',
    'pi':'π','sigma':'σ','rho':'ρ','omega':'ω','Omega':'Ω',
    'Gamma':'Γ','Lambda':'Λ','Sigma':'Σ','Psi':'Ψ','Pi':'Π',
    'infty':'∞','parallel':'∥','perp':'⊥','angle':'∠','triangle':'△',
    'gg':'≫','ll':'≪','gtrsim':'≳','lesssim':'≲',
    'sum':'Σ','prod':'∏','int':'∫',
    'dots':'…','ldots':'…','cdots':'⋯','vdots':'⋮','ddots':'⋱',
    'hbar':'ℏ','partial':'∂','nabla':'∇','prime':'′','degree':'°','circ':'°',
    'times':'×','div':'÷','pm':'±','mp':'∓','cdot':'·',
    'le':'≤','leq':'≤','ge':'≥','geq':'≥','ne':'≠','neq':'≠',
    'to':'→','rightarrow':'→','longrightarrow':'⟶','leftarrow':'←',
    'in':'∈','notin':'∉','subset':'⊂','cup':'∪','cap':'∩','emptyset':'∅',
    'therefore':'∴','because':'∵',
    'rightleftharpoons':'⇌','uparrow':'↑','downarrow':'↓','updownarrow':'↕',
    'quad':'　','qquad':'　　',
    'big':'','Big':'','bigg':'','Bigg':'','displaystyle':'','textstyle':'','limits':'','nolimits':'',
}

GLUE_CMDS = sorted(MAP.keys(), key=len, reverse=True)

def balanced(s, i):
    """s[i]=='{' → 返回 (inner, index_after_close)"""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return s[i+1:j], j+1
    return s[i+1:], len(s)

def replace_cmd_arg(s, cmd, fn):
    pat = '\\' + cmd
    out = []
    i = 0
    n = len(s)
    while True:
        k = s.find(pat, i)
        if k < 0:
            out.append(s[i:])
            break
        j = k + len(pat)
        if j < n and s[j].isalpha():
            out.append(s[i:j])
            i = j
            continue
        out.append(s[i:k])
        while j < n and s[j] == ' ':
            j += 1
        if j < n and s[j] == '{':
            inner, nxt = balanced(s, j)
            out.append(fn(inner))
            i = nxt
        elif j < n and s[j] == '\\':
            m = re.match(r'\\[a-zA-Z]+', s[j:])
            out.append(fn(m.group(0)))
            i = j + len(m.group(0))
        else:
            out.append(fn(s[j:j+1]))
            i = j + 1
    return ''.join(out)

def read_arg(s, j):
    n = len(s)
    while j < n and s[j] == ' ':
        j += 1
    if j >= n:
        return '', j
    if s[j] == '{':
        inner, nxt = balanced(s, j)
        return inner, nxt
    m = re.match(r'\\[a-zA-Z]+', s[j:])
    if m:
        return m.group(0), j + len(m.group(0))
    return s[j], j + 1

def norm_frac(s):
    for _ in range(6):
        changed = False
        out = []
        i = 0
        n = len(s)
        while i < n:
            m = re.match(r'\\(d|t)?frac(?![a-zA-Z])', s[i:])
            if m:
                j = i + len(m.group(0))
                a1, j = read_arg(s, j)
                a2, j = read_arg(s, j)
                out.append('\\frac{%s}{%s}' % (a1, a2))
                i = j
                changed = True
            else:
                out.append(s[i])
                i += 1
        s = ''.join(out)
        if not changed:
            break
    return s

def convert(t):
    t = t.replace('\\$', '＄')
    def _glue(m):
        name = m.group(1)
        nxt = t[m.end():m.end()+1]
        if name in MAP and nxt and re.match(r'[A-Za-z0-9\\]', nxt):
            return '\\' + name + ' '
        return m.group(0)
    t = re.sub(r'\\([a-zA-Z]+)', _glue, t)
    t = re.sub(r'\\(sin|cos|tan|ln|log|exp|max|min)([0-9A-Za-z])', r'\\\1 \2', t)
    t = norm_frac(t)
    t = replace_cmd_arg(t, 'sqrt', lambda x: '√(' + convert(x) + ')')
    t = replace_cmd_arg(t, 'xrightarrow', lambda x: '→(' + x + ')')
    for c in ('overset', 'underset', 'boxed', 'mathcal', 'mathbb', 'operatorname', 'boldsymbol', 'underbrace', 'overbrace', 'underline'):
        t = replace_cmd_arg(t, c, lambda x: x)
    t = replace_cmd_arg(t, 'dot', lambda x: x.strip() + '\u0307' if x.strip() else x)
    t = replace_cmd_arg(t, 'bar', lambda x: x.strip() + '\u0304' if x.strip() else x)
    t = replace_cmd_arg(t, 'vec', lambda x: x.strip() + '\u20d7' if x.strip() else x)
    t = replace_cmd_arg(t, 'hat', lambda x: x.strip() + '\u0302' if x.strip() else x)
    t = t.replace('^{\\circ}', '°').replace('^\\circ', '°')
    t = re.sub(r'\\([a-zA-Z]+)', lambda m: MAP.get(m.group(1), m.group(0)), t)
    t = t.replace('\\not=', '≠').replace('\\not =', '≠')
    return t

if __name__ == '__main__':
    for x in [r'$s=ut+\tfrac12at^2$', r'$\cos75°$', r'$\ln2$', r'$5 \mu\text{Ci}$', r'$\frac1v=\frac1f-\frac1u$',
              r'$t=\frac1\lambda\lnN_0$', r'$\frac{|{-1.0-0}|}{3.5-1.5}$', r'$\bar\nu$', r'$\left(\frac{a}{b}\right)$',
              r'$T-15=\frac{45\,600}{780}=58.5^\circ\Rightarrow T\approx73.5^\circ$']:
        print(repr(x), '->', repr(convert(x)))

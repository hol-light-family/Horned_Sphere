#!/usr/bin/env python3
# Make definitions.tex and statements.tex: pairs of exact quotations, the
# blueprint and the HOL Light text, cut out of the sources by this script.
#
#   cd doc/src/pairs; python3 pairs.py
#   pdflatex definitions; pdflatex statements    (each twice)
#
# The blueprint has to be built first (in doc/src), since the two documents
# refer to its numbers.
#
# A pair is (heading, blueprint quote, HOL quotes).  A blueprint quote is
# (file, first words, last words): the text from the first occurrence of the
# first words up to the next occurrence of the last words.  A HOL quote is a
# name, the term of `let name = ...` (the text between the backquotes), or
# (name, first words, last words) for a part of that term.

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
# where the HOL Light files are, and how the PDFs name their directory
ML_DIR = os.path.join(os.path.dirname(os.path.dirname(TOP)), 'src')
ML_SHOWN = 'src'
ML = ['s1-standard.ml', 's2-systems.ml', 's3-hooked.ml', 's4-templates.ml',
      's5-example.ml']


def read(path):
  with open(path) as f:
    return f.read()


def line_of(text, pos):
  return text.count('\n', 0, pos) + 1


ERRORS = []


def cut(text, first, last, where):
  i = text.find(first)
  if i < 0:
    ERRORS.append('not found in %s: %r' % (where, first))
    return 0, ''
  j = text.find(last, i)
  if j < 0:
    ERRORS.append('not found in %s after %r: %r' % (where, first, last))
    return 0, ''
  return i, text[i:j + len(last)]


BLOCKS = {}
for name in ML:
  text = read(os.path.join(ML_DIR, name))
  for m in re.finditer(r'^let ([A-Za-z0-9_]+) = (?:prove|new_definition|'
                       r'define)\s*\(?`', text, re.M):
    start = m.end()
    end = text.index('`', start)
    BLOCKS[m.group(1)] = (name, line_of(text, start), text[start:end])


def hol(q):
  if isinstance(q, str):
    name, first, last = q, None, None
  else:
    name, first, last = q
  if name not in BLOCKS:
    sys.exit('no HOL item %s' % name)
  file, line, term = BLOCKS[name]
  if first is None:
    return file, line, term
  i, part = cut(term, first, last, name)
  return file, line + term.count('\n', 0, i), part


def blueprint(file, first, last):
  text = read(os.path.join(TOP, file))
  i, part = cut(text, first, last, file)
  return file, line_of(text, i), part


def dedent(s):
  lines = s.split('\n')
  if len(lines) == 1:
    return s.strip()
  first = lines[0].strip()
  rest = [l for l in lines[1:]]
  n = min([len(l) - len(l.lstrip()) for l in rest if l.strip()] or [0])
  return '\n'.join([first] + [l[n:] for l in rest]).rstrip()


PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[margin=25mm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{enumitem}
\usepackage{xr}
\externaldocument{../blueprint}
\setlength{\emergencystretch}{3em}
\newcommand{\R}{\mathbb{R}}
\newcommand{\Z}{\mathbb{Z}}
\newcommand{\N}{\mathbb{N}}
\newcommand{\CC}{\mathbb{C}}
\newcommand{\T}{\mathbb{T}}
\newcommand{\W}{\mathcal{W}}
\newcommand{\Wp}{\mathcal{W}^{+}}
\newcommand{\eps}{\varepsilon}
\newcommand{\e}{\mathbf{e}}
\newcommand{\cR}{\mathcal{R}}
\DeclareMathOperator{\fr}{fr}
\DeclareMathOperator{\intr}{int}
\DeclareMathOperator{\cl}{cl}
\DeclareMathOperator{\diam}{diam}
\DeclareMathOperator{\clamp}{clamp}
\newcommand{\norm}[1]{\lVert #1\rVert}
\newcommand{\abs}[1]{\lvert #1\rvert}
\newcommand{\restr}[2]{#1|_{#2}}
\newcommand{\Lo}{L^{\circ}}
\newcommand{\Do}{D^{\circ}}
\newcommand{\Nb}{\overline{N}}
\newcommand{\Yb}{\overline{Y}}
\newcommand{\cc}{\textsc{compactness}}
\newcommand{\ch}{\textsc{choice}}
\begin{document}
"""


def write(out, title, pairs):
  parts = [PREAMBLE, '\\section*{%s}\n' % title]
  for head, bq, hqs in pairs:
    f, l, text = blueprint(*bq)
    text = re.sub(r'\\end\{(definition|lemma|theorem)\}$', '', text.strip())
    parts.append('\\subsection*{%s}\n' % head)
    parts.append('\\noindent\\texttt{%s}, line %d:\n' % (f, l))
    parts.append('\\begin{quote}\n%s\n\\end{quote}\n' % text.strip())
    for hq in hqs:
      f, l, term = hol(hq)
      parts.append('\\noindent\\texttt{%s/%s}, line %d:\n'
                   % (ML_SHOWN, f, l))
      parts.append('\\begin{verbatim}\n%s\n\\end{verbatim}\n' % dedent(term))
  parts.append('\\end{document}\n')
  with open(os.path.join(HERE, out), 'w') as f:
    f.write(''.join(parts))


S1, S2, S3 = 's1-standard.tex', 's2-systems.tex', 's3-hooked.tex'
S4, S5 = 's4-templates.tex', 's5-example.tex'

DEFINITIONS = [
  ('Definition 1.1(a)',
   (S1, 'For\n$z=(z_1,z_2)', 'max(\\abs{z_1},\\abs{z_2})$.'),
   ['supnorm']),
  ('Definition 1.1(c)',
   (S1, '\\item $\\e(t)=', 'for $t\\in\\R$.'),
   ['ee']),
  ('Definition 1.1(c)',
   (S1, '$\\T=\\{z\\in\\CC', 'the disk.'),
   ['circle', 'disk', 'DEFINITION_1_1_C']),
  ('Definition 1.1(c)',
   (S1, '$S^2=\\{x', '=1\\}$.'),
   [('THEOREM_2_6', 'sphere(vec 0:real^3,&1)', 'sphere(vec 0:real^3,&1)')]),
  ('Definition 1.1(d)',
   (S1, 'A \\emph{loop} in $X$', 'u\\colon\\T\\to X$.'),
   ['loop_in']),
  ('Definition 1.1(d)',
   (S1, 'It is\n\\emph{null-homotopic', 'B^2\\to X$.'),
   ['nullhomotopic_in']),
  ('Definition 1.1(d)',
   (S1, 'Two\nmaps $u,u', 'h(1,\\cdot)=u\'$.'),
   ['homotopic_in']),
  ('Definition 1.1(d)',
   (S1, '$X$ is\n\\emph{simply connected}', 'null-homotopic in $X$.'),
   ['DEFINITION_1_1_D']),
  ('Definition 1.1(e)',
   (S1, 'For a compact $K', '\\emph{the unbounded component}.'),
   ['DEFINITION_1_1_E']),
  ('Definition 1.1(f)',
   (S1, 'A word $v$ \\emph{extends} $w$',
    'and \\emph{properly} if also $v\\ne w$.'),
   ['extends']),
  ('Definition 1.1(f)',
   (S1, 'Two words are\n\\emph{incomparable}', 'and the other $w1$.'),
   ['incomparable', 'DEFINITION_1_1_F']),
  ('Definition 1.1(f)',
   (S1, 'A \\emph{branch} is', 'the word $\\beta_1\\ldots\\beta_n$.'),
   [('branch', 'qv(list_of_seq b n)', 'qv(list_of_seq b n)')]),
  ('Definition 1.1(g)',
   (S1, '\\item $I=[-1,1]$', '\\{z:\\norm{z}=1\\}$.'),
   ['sq', 'sqo', 'sqj', 'DEFINITION_1_1_G_Q', 'DEFINITION_1_1_G_J']),
  ('Definition 1.3',
   (S1, '$\\cR$ is the set of maps', 'for all $t\\in[0,1]$.'),
   ['rlift', 'classR']),
  ('Definition 1.3',
   (S1, 'Such an $\\tilde r$ is unique', '(Lemma~\\ref{lib}(k)).'),
   ['DEFINITION_1_3']),
  ('Definition 1.6',
   (S1, '$\\T\\vee\\T=', 'b=1\\}$.'),
   ['wedge']),
  ('Definition 1.6',
   (S1, 'The \\emph{commutator\nloop}', '\\end{array}\n\\]'),
   ['commloop', 'chat', 'LEMMA_1_7_A_TABLE', 'DEFINITION_1_6_CHAT']),
  ('Definition 1.6',
   (S1, 'For $r\\in\\cR$ we put', 'where $\\hat c=(\\hat c_1,\\hat c_2)$.'),
   ['commr', 'chatr']),
  ('Definition 1.6',
   (S1, 'The\n\\emph{grid}', '$\\kappa(s,t)=1$ otherwise.'),
   ['grid', 'collapse']),
  ('Definition 1.9',
   (S1, '$\\varphi_0,\\varphi_1\\colon', '$J_1=\\varphi_1(J)$.'),
   ['phi', 'pants', 'cuff']),
  ('Definition 1.11',
   (S1, '$\\nu\\colon J\\to\\T$', '$t\\in\\R$.\n\\end{definition}'),
   ['nu', 'esq', 'DEFINITION_1_11']),
  ('Definition 1.14',
   (S1, 'The \\emph{standard sphere} is',
    'the \\emph{standard sphere with two holes}.'),
   ['emb', 'cross3', 'stdM', 'stdA']),
  ('Definition 1.14',
   (S1, 'Let $\\iota_0(z)', '\\Gamma_v=p_v(J).\n\\]'),
   ['iota', 'phiw', 'pmap', 'qv', 'piv', 'gamv']),
  ('Definition 1.14',
   (S1, 'For $n\\ge 1$ let $M_n', '\\abs v=n\\}$.'),
   ['stdMn', 'stdK']),
  ('Lemma 1.16(a), the branch of $x$',
   (S1, 'For every $x\\in K$ there is a unique branch',
    'the \\emph{branch of $x$}.'),
   ['branch', 'LEMMA_1_16_A_BRANCH']),
  ('Definition 2.1',
   (S2, 'A \\emph{system} consists of', '\\end{enumerate}'),
   ['system']),
  ('Definition 2.1',
   (S2, 'The \\emph{sphere} of the system', '\\Wp\\}$.'),
   ['sysS', 'sysphere']),
  ('Lemma 2.3, the homeomorphisms',
   (S2, 'In a system there are homeomorphisms', '\\]\n\\end{lemma}'),
   ['coherent']),
  ('Definition 2.4',
   (S2, 'Let $g_A$ and the $g_v$ be as in', '\\end{itemize}'),
   ['paramF', 'DEFINITION_2_4']),
  ('Definition 3.1',
   (S3, 'In a system, for $n\\ge1$ and $w\\in\\W$, put', '\\end{gather*}'),
   ['stageS', 'stageSigma', 'stageR']),
  ('Definition 3.3',
   (S3, 'A \\emph{hooked system} is', '\\end{enumerate}\n\\end{definition}'),
   ['lo', 'dlo', 'nb', 'hooked']),
  ('Definition 3.4',
   (S3, 'In a hooked system, for $n\\ge1$,\n\\[', '\\]\n\\end{definition}'),
   ['stageY', 'stageYbar']),
  ('Definition 3.6',
   (S3, 'In a hooked system define maps $h^n_v', '\\]\n\\end{definition}'),
   ['wall', 'DEFINITION_3_6', 'DEFINITION_3_6_CIRCLE']),
  ('Remark after Definition 3.6',
   (S3, 'By Lemma~\\ref{lem:domains}(c) and~(d) the first case',
    'so the definition makes sense.'),
   ['DEFINITION_3_6_SENSE']),
  ('Definition 3.8',
   (S3, 'For a continuous $u\\colon\\T\\to\\T$ define',
    'Lemma~\\ref{lem:c}(a).'),
   ['kap', 'DEFINITION_3_8']),
  ('Definition 4.1',
   (S4, 'A \\emph{template} consists of',
    '\\end{enumerate}\n\\end{definition}'),
   ['tlo', 'tdo', 'tnb', 'template']),
  ('Definition 4.2',
   (S4, 'For a template and $w=w_1', 'of the template.'),
   ['sw', 'swinv', 'genG', 'genL', 'genD', 'genC', 'genP', 'gena',
    'gentheta', 'DEFINITION_4_2', 'DEFINITION_4_2_INVERSE']),
  ('Section 5, notation',
   (S5, 'for a subset $X$ of\\/ $\\R^2$', '\\max(l,\\min(h,v))$.'),
   ['scaled', 'clamp']),
  ('Definition 5.1',
   (S5, '$G=20Q\\times[-10,10]$', '\\]\n\\end{definition}'),
   ['exG', 'exL', 'exD', 'exC', 'exs', 'exsinv']),
  ('Definition 5.3',
   (S5, 'Recall that $20J_0$', '\\end{itemize}\n\\end{definition}'),
   ['explate', 'exprongm', 'exprongp', 'exrho', 'exP', 'excc', 'exsigma',
    'exg0']),
  ('Definition 5.5',
   (S5, 'Let $u(x)=', '\\end{itemize}\n\\end{definition}'),
   ['exu', 'exa', 'extN', 'extG', 'exomega', 'extheta']),
  ('Definition 5.9',
   (S5, 'For $q=(q_1,q_2)\\in20J$ and $v\\in[0,4]$', '\\]\n\\end{definition}'),
   ['exk', 'exgA', 'exA', 'exAm', 'exPhi', 'extheta0', 'exgamma']),
  ('Theorem 5.12, the sphere',
   (S5, 'Let $\\Sigma$ be the sphere of the system', '\\Bigr).\n\\]'),
   ['horned', ('THEOREM_5_12', 'horned = sysphere', '(genP exs exP)')]),
]


STATEMENTS = [
  ('Lemma 1.2(a)', (S1, '\\item A continuous injective map',
                    'onto its image.'),
   ['LEMMA_1_2_A']),
  ('Lemma 1.2(b)', (S1, '\\item (Pasting.)', 'continuous on $X$.'),
   ['LEMMA_1_2_B']),
  ('Lemma 1.2(c)', (S1, '\\item (Logarithm.)', '\\psi\\colon X\\to\\R$.'),
   ['LEMMA_1_2_C', 'LEMMA_1_2_C_INTERVAL']),
  ('Lemma 1.2(d)', (S1, '\\item If $F_1\\supset', 'is not empty.'),
   ['LEMMA_1_2_D', 'LEMMA_1_2_D_NEST']),
  ('Lemma 1.2(e)', (S1, '\\item If $u$ and $u\'$ are homotopic',
                    'so is $u\'$.'),
   ['LEMMA_1_2_E']),
  ('Lemma 1.2(f)', (S1, '\\item The frontier of a compact convex',
                    'to $S^2$.'),
   ['LEMMA_1_2_F']),
  ('Lemma 1.2(g)', (S1, '\\item Convex sets, and', 'is simply connected.'),
   ['LEMMA_1_2_G', 'LEMMA_1_2_G_PUNCTURED', 'LEMMA_1_2_G_HOMEOMORPHIC']),
  ('Lemma 1.2(h)', (S1, '\\item A continuous injective function', 'monotone.'),
   ['LEMMA_1_2_H']),
  ('Lemma 1.2(i)', (S1, '\\item (Quotient.)',
                    'continuous on $X$.\n\\item (Inter'),
   ['LEMMA_1_2_I']),
  ('Lemma 1.2(j)', (S1, '\\item (Intermediate values.)', 'two of its values.'),
   ['LEMMA_1_2_J']),
  ('Lemma 1.2(k)', (S1, '\\item A continuous function on a connected set',
                    '$\\T$ are connected.'),
   ['LEMMA_1_2_K', 'LEMMA_1_2_K_PAIR', 'LEMMA_1_2_K_REAL',
    'LEMMA_1_2_K_CONNECTED']),
  ('Lemma 1.4(a)', (S1, '\\item The identity of\\/ $\\T$ is in',
                    '$\\tilde r(t)=t$.'),
   ['LEMMA_1_4_A']),
  ('Lemma 1.4(b)', (S1, '\\item If $r,s\\in\\cR$', 'r\\circ\\tilde s$.'),
   ['LEMMA_1_4_B']),
  ('Lemma 1.4(c)', (S1, '\\item Every $r\\in\\cR$ is continuous',
                    'the identity.'),
   ['LEMMA_1_4_C']),
  ('Lemma 1.5', (S1, 'Let $u\\colon\\T\\to\\T$ and let $f',
                 'the identity of\\/ $\\T$ is not.'),
   ['LEMMA_1_5', 'LEMMA_1_5_ID']),
  ('Lemma 1.7(a)', (S1, '\\item $c$ is well defined and continuous',
                    '$c^{\\mathrm{id}}=c$.'),
   ['LEMMA_1_7_A_TABLE', 'LEMMA_1_7_A', 'LEMMA_1_7_A_R', 'LEMMA_1_7_A_ID']),
  ('Lemma 1.7(b)', (S1, '\\item $\\hat c^{\\,r}$ is continuous',
                    'for $t\\in[0,1]$.'),
   ['LEMMA_1_7_B']),
  ('Lemma 1.7(c)', (S1, '\\item $\\kappa$ is continuous', '(s,t)\\in\\Z^2$.'),
   ['LEMMA_1_7_C']),
  ('Lemma 1.7(d)', (S1, '\\item $\\kappa(\\hat c^{\\,r}(t))',
                    '\\tilde r(\\min(4t,1))$.'),
   ['LEMMA_1_7_D']),
  ('Lemma 1.8', (S1, 'Let $r\\in\\cR$, let $H_0,H_1', 'depends only on $r$.'),
   ['LEMMA_1_8']),
  ('Lemma 1.10(a)', (S1, '\\item $\\varphi_i(Q)\\subset', '=\\emptyset$.'),
   ['LEMMA_1_10_A']),
  ('Lemma 1.10(b)', (S1, '\\item $Q=\\Pi\\cup', '=J_i$.'),
   ['LEMMA_1_10_B']),
  ('Lemma 1.10(c)', (S1, '\\item $\\Pi$ is compact', 'pairwise disjoint.'),
   ['LEMMA_1_10_C']),
  ('Lemma 1.10(d)', (S1, '\\item The reflection', 'onto itself.'),
   ['LEMMA_1_10_D']),
  ('Lemma 1.10(e)', (S1, '\\item $\\{z:\\frac{19}{20}', '\\subset\\Pi$.'),
   ['LEMMA_1_10_E']),
  ('Lemma 1.12', (S1,
                  'Let $u$ be a homeomorphism of $J$ onto itself. '
                  'Then there are',
                  'decreasing if $\\sigma=-1$.'),
   ['LEMMA_1_12']),
  ('Lemma 1.13', (S1,
                  'Let $u$ be a homeomorphism of $J$ onto itself. '
                  'Then there is',
                  '$U(J_1)=J_1$.'),
   ['LEMMA_1_13']),
  ('Lemma 1.15(a)', (S1, '\\item $M=A^*\\cup Q_0', 'Q_1=\\emptyset$.'),
   ['LEMMA_1_15_A']),
  ('Lemma 1.15(b)', (S1, '\\item $p_v$ is a homeomorphism',
                     'pairwise disjoint.'),
   ['LEMMA_1_15_B']),
  ('Lemma 1.15(c)', (S1, '\\item $Q_v=\\Pi_v\\cup', 'Q_{v1}=\\emptyset$.'),
   ['LEMMA_1_15_C']),
  ('Lemma 1.15(d)', (S1, '\\item $Q_{vj}\\subset p_v(Q^\\circ)$',
                     'meet $\\Gamma_v$.'),
   ['LEMMA_1_15_D']),
  ('Lemma 1.15(e)', (S1, '\\item $\\diam Q_v', '10^{1-\\abs v}$.'),
   ['LEMMA_1_15_E']),
  ('Lemma 1.15(f)', (S1, '\\item If $u$ extends $v$ then $Q_u',
                     'Q_{u\'}=\\emptyset$.'),
   ['LEMMA_1_15_F']),
  ('Lemma 1.15(g)', (S1, '\\item $M=M_n\\cup', 'for $n\\ge1$.'),
   ['LEMMA_1_15_G']),
  ('Lemma 1.15(h)', (S1, '\\item $A^*\\cap\\Pi_i=\\Gamma_i$', 'are disjoint.'),
   ['LEMMA_1_15_H']),
  ('Lemma 1.15(i)', (S1, '\\item $M\\cong S^2$.', '$M\\cong S^2$.'),
   ['LEMMA_1_15_I']),
  ('Lemma 1.16(a)', (S1, '\\item For every $x\\in K$', 'are equal.'),
   ['LEMMA_1_16_A', 'LEMMA_1_16_A_BRANCH']),
  ('Lemma 1.16(b)', (S1, '\\item $M\\setminus K=', 'v\\in\\Wp\\}$.'),
   ['LEMMA_1_16_B']),
  ('Lemma 1.16(c)', (S1, '\\item If $x\\in M\\setminus K$', 'of $x$ in $M$.'),
   ['LEMMA_1_16_C']),
  ('Lemma 1.16(d)', (S1, '\\item If $x\\in K$ has branch', 'of $x$ in $M$.'),
   ['LEMMA_1_16_D']),
  ('Lemma 1.16(e)', (S1, '\\item For $v\\in\\Wp$, every point',
                     'that extends $v$.'),
   ['LEMMA_1_16_E']),
  ('Lemma 2.2(a)', (S2, '\\item $C_i\\subset A\\cap P_i$',
                    'pairwise disjoint.'),
   ['LEMMA_2_2_A']),
  ('Lemma 2.2(b)', (S2, '\\item If $u$ extends $w$ then $G_u',
                    'no gap is empty.'),
   ['LEMMA_2_2_B']),
  ('Lemma 2.2(c)', (S2, '\\item Put $X_v=', 'X_{u\'}=\\emptyset$.'),
   ['LEMMA_2_2_C']),
  ('Lemma 2.2(d)', (S2, '\\item If $u$ extends $v$ properly then $P_v',
                    '=\\emptyset$.'),
   ['LEMMA_2_2_D']),
  ('Lemma 2.2(e)', (S2, '\\item If $w\\ne\\eps$ then', '=\\emptyset$.'),
   ['LEMMA_2_2_E']),
  ('Lemma 2.2(f)', (S2, '\\item $A\\cap P_i=C_i$', 'are disjoint.'),
   ['LEMMA_2_2_F']),
  ('Lemma 2.3', (S2, 'In a system there are homeomorphisms',
                 '\\]\n\\end{lemma}'),
   ['LEMMA_2_3']),
  ('Lemma 2.5(a)', (S2, '\\item On $M\\setminus K$', 'without conflict.'),
   ['LEMMA_2_5_A']),
  ('Lemma 2.5(b)', (S2, '\\item For every branch', 'exactly one point.'),
   ['LEMMA_2_5_B']),
  ('Lemma 2.5(c)', (S2, '\\item $F(A^*)=A$', 'for $v\\in\\Wp$.'),
   ['LEMMA_2_5_C']),
  ('Lemma 2.5(d)', (S2, '\\item $F(Q_{wi})', 'i\\in\\{0,1\\}$.'),
   ['LEMMA_2_5_D']),
  ('Theorem 2.6', (S2, 'In a system, $F$ is a homeomorphism',
                   'does not meet\n$S$.'),
   ['THEOREM_2_6']),
  ('Lemma 3.2(a)', (S3, '\\item the gaps $G_u$', 'pairwise disjoint;'),
   ['LEMMA_3_2_A']),
  ('Lemma 3.2(b)', (S3, '\\item $\\Sigma_n$ is compact', '=\\Sigma_n$;'),
   ['LEMMA_3_2_B']),
  ('Lemma 3.2(c)', (S3, '\\item $\\Sigma_{n+1}\\cap G_w=R_w$;', '=R_w$;'),
   ['LEMMA_3_2_C']),
  ('Lemma 3.2(d)', (S3, '\\item $\\Sigma\\subset\\Sigma_n$', '=\\Sigma$.'),
   ['LEMMA_3_2_D']),
  ('Lemma 3.5(a)', (S3, '\\item $\\Yb_1=', 'G_\\eps)$.'),
   ['LEMMA_3_5_A']),
  ('Lemma 3.5(b)', (S3, '\\item $\\fr G_{wi}\\setminus', '\\subset\\Nb_w$.'),
   ['LEMMA_3_5_B']),
  ('Lemma 3.5(c)', (S3, '\\item $\\Yb_{n+1}\\cap G_w=\\Nb_w$.', '=\\Nb_w$.'),
   ['LEMMA_3_5_C']),
  ('Lemma 3.5(d)', (S3, '\\item Let $Z=', '\\]'),
   ['LEMMA_3_5_D']),
  ('Lemma 3.5(e)', (S3, '\\item $Y_1\\subset Y_n$', 'any gap.'),
   ['LEMMA_3_5_E']),
  ('Lemma 3.5(f)', (S3, '\\item $\\Lo_w\\cup(D_{w0}',
                    'domain of $\\theta_w$.'),
   ['LEMMA_3_5_F']),
  ('Lemma 3.7(a)', (S3, '\\item every $h^n_v$ is continuous', 'on $\\Yb_n$;'),
   ['LEMMA_3_7_A']),
  ('Lemma 3.7(b)', (S3, '\\item at every point of\\/ $\\Yb_n$ at most one',
                    'from $1$;'),
   ['LEMMA_3_7_B']),
  ('Lemma 3.7(c)', (S3, '\\item on $\\Lo_w$ we have', 'are $1$;'),
   ['LEMMA_3_7_C']),
  ('Lemma 3.7(d)', (S3, '\\item $h^{n+1}_{wi}=c_i\\circ h^n_w$ on $Y_1$.',
                    'on $Y_1$.'),
   ['LEMMA_3_7_D']),
  ('Lemma 3.9', (S3, 'Let $u\\colon\\T\\to\\T$ be continuous, $n\\ge1$',
                 'null-homotopic in $\\T$.\n\\end{lemma}'),
   ['LEMMA_3_9']),
  ('Theorem 3.10', (S3, 'In a hooked system the loop $\\gamma$',
                    '\\R^3\\setminus\\Sigma$.'),
   ['THEOREM_3_10']),
  ('Theorem 3.11', (S3, 'In a hooked system in which',
                    'not simply connected.'),
   ['THEOREM_3_11']),
  ('Theorem 3.12', (S3, 'In a hooked system there is no homeomorphism',
                    '=S^2$.'),
   ['THEOREM_3_12']),
  ('Theorem 4.3', (S4,
                   'The sets and maps of Definition~\\ref{def:generated} form',
                   'hooked system.'),
   ['THEOREM_4_3']),
  ('Lemma 5.2(a)', (S5, '\\item (T1), (T2) and (T3) hold', '=\\frac1{10}$.'),
   ['LEMMA_5_2_A']),
  ('Lemma 5.2(b)', (S5, '\\item $G_0=[-1,1]', '[-7,-3]$.'),
   ['LEMMA_5_2_B']),
  ('Lemma 5.2(c)', (S5, '\\item $s_0(D_0)$ and $s_0(D_1)$', 'of $G_1$.'),
   ['LEMMA_5_2_C']),
  ('Lemma 5.2(d)', (S5, '\\item $s_0$ maps the faces $x=-20$',
                    'planes $x=\\mp2$.'),
   ['LEMMA_5_2_D']),
  ('Lemma 5.4(a)', (S5, '\\item A point $(x,y,z)$ of a prong',
                    'where $\\tau=0$.'),
   ['LEMMA_5_4_A']),
  ('Lemma 5.4(b)', (S5, '\\item $g_0$ is a homeomorphism',
                    'g_0(J_1)=s_0(C_1)$.'),
   ['LEMMA_5_4_B']),
  ('Lemma 5.4(c)', (S5, '\\item $\\varrho\\circ g_0$', 'So (T4) holds.'),
   ['LEMMA_5_4_C']),
  ('Lemma 5.4(d)', (S5, '\\item (T5) holds.', '(T5) holds.'),
   ['LEMMA_5_4_D']),
  ('Lemma 5.6(a)', (S5, '\\item At the corners', '[0,1]\\times20J$.'),
   ['LEMMA_5_6_A']),
  ('Lemma 5.6(b)', (S5, '\\item $\\omega_1(q)=', 'otherwise.'),
   ['LEMMA_5_6_B']),
  ('Lemma 5.6(c)', (S5, '\\item For $r=19$ the two clauses', 'agree.'),
   ['LEMMA_5_6_C']),
  ('Lemma 5.7(a)', (S5, '\\item If $\\abs y<2$ and $z=u(x)$',
                    'have $z\\ge7$.'),
   ['LEMMA_5_7_A']),
  ('Lemma 5.7(b)', (S5, '\\item If $\\abs x<2$ and $-z=u(y)$',
                    'have $z\\le-7$.'),
   ['LEMMA_5_7_B']),
  ('Lemma 5.8', (S5, '(T6) holds.\n\\end{lemma}', '(T6) holds.\n\\end{lemma}'),
   ['LEMMA_5_8']),
  ('Lemma 5.10(a)', (S5, '\\item $A_1\\subset', '\\abs y\\le20$.'),
   ['LEMMA_5_10_A']),
  ('Lemma 5.10(b)', (S5, '\\item $g_A$ is a homeomorphism', 'So (T7) holds.'),
   ['LEMMA_5_10_B']),
  ('Lemma 5.10(c)', (S5, '\\item If $\\abs y<20$ and $(x,z)$', '\\in L$.'),
   ['LEMMA_5_10_C']),
  ('Lemma 5.10(d)', (S5, '\\item (T8) holds.', '(T8) holds.'),
   ['LEMMA_5_10_D']),
  ('Lemma 5.10(e)', (S5, '\\item (T9) holds, and',
                     '\\R^3\\setminus(A\\cup G)$.'),
   ['LEMMA_5_10_E']),
  ('Theorem 5.11', (S5, 'The sets and maps of Definitions',
                    'form a template.'),
   ['THEOREM_5_11']),
  ('Theorem 5.12', (S5, 'Then\n\\begin{enumerate}[label=(\\Alph*)]',
                    '\\end{enumerate}\n\\end{theorem}'),
   ['THEOREM_5_12']),
]


if __name__ == '__main__':
  write('definitions.tex', 'Definitions: the blueprint and HOL Light',
        DEFINITIONS)
  write('statements.tex', 'Statements: the blueprint and HOL Light',
        STATEMENTS)
  if ERRORS:
    sys.exit('\n'.join(ERRORS))

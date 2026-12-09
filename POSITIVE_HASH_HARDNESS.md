# NP-Completeness at Positive Hash Width

## Scope

The explicit affine hash family in [EXPLICIT_SRC_HASH.md](EXPLICIT_SRC_HASH.md)
admits a deterministic many-one NP-hardness reduction even when the output width
is fixed to `m=1` and the combined hash matrix has full row rank. This closes the
literal positive-width hardness question previously recorded as T2.

This is a statement about a decision language whose seed is part of the input.
The reduction chooses its seed. It is not a randomized isolation theorem, a
unique-witness hardness theorem, or a hardness result for typical random seeds.

## 1. Language and parameters

Use the verifier in [FORMAL_LAYERED_LANGUAGE.md](FORMAL_LAYERED_LANGUAGE.md) with
the per-vertex affine hash

```text
h_S(W) = b XOR XOR_v A_v z_v(W),
z_v(W) = (1, alpha_v)  if v is selected,
         0^(d+1)      otherwise.
```

The theorem concerns the variable-parameter language with a polynomial-size
encoding, and already holds for fixed assignment width `d=1` and hash width
`m=1`. The number of layers and vertices may grow with the source instance.
It does not establish hardness for an independently prescribed relation such as
`t=log^2 n` without a padding reduction.

## 2. First observation: output width does not exclude a zero hash

At any positive width, the documented family contains the seed with `b=0` and
all `A_v=0`. Its hash is identically zero. The ordinary clause-compatibility
reduction therefore already proves positive-width hardness if every seed of
the documented family is permitted.

Calling the family pairwise independent is consistent with this observation:
pairwise independence is a property of the distribution over seeds, not a
requirement that every individual seed filter witnesses or isolate a solution.

The next construction also avoids an identically zero hash on the unconstrained
witness domain.

## 3. A nonconstant, rank-one hash

Given a 3CNF `F=C_1 AND ... AND C_t`, make the usual compatibility graph:

1. Layer `r` contains one vertex for each satisfying assignment to the distinct
   variables appearing in `C_r`.
2. Two vertices from different layers are adjacent exactly when those local
   assignments agree on every variable they share.
3. Every local formula attached to a vertex is `TOP`, every candidate mask
   permits its layer's vertices, and all auxiliary assignment masks initially
   permit both bits.

Each clause has at most three distinct variables, so it has at most eight
local assignments. Repeated literals or a tautological clause do not change
the construction. A conventional non-tautological clause on three distinct
variables has seven satisfying assignments. Empty or degenerate source cases
may be handled directly or by the same empty-layer convention.

Append a new, singleton layer containing a vertex `s`. Join `s` to every vertex
in every original layer. Set `phi_s=TOP` and restrict its auxiliary assignment
mask to `{0}`. A layered witness must select `s` because it selects one vertex
from every layer.

Choose the width-one affine seed

```text
b = 0,
A_s = (0,1),
A_v = (0,0) for every v != s.
```

The first column of `A_s` is the presence-bit coefficient; the second is the
auxiliary-assignment coefficient. The combined `1 x (2|V|)` matrix has one
nonzero entry and therefore rank one. For every syntactically valid layered
witness,

```text
h_S(W) = alpha_s.
```

This hash is nonconstant before assignment-mask restrictions: changing only
the sentinel's auxiliary bit changes the hash. Every witness satisfying the
instance masks, however, has `alpha_s=0`, so it passes the hash test.

## 4. Exact many-one equivalence

### Theorem

The affine-hashed layered language is NP-complete on the slice `d=m=1` with a
full-row-rank hash matrix, when the number of layers is an input parameter.

### Proof

If `F` is satisfiable, restrict a satisfying global assignment to each clause.
The selected local assignments agree on shared variables, so their vertices
form a layered clique. Add `s`, choose any permitted auxiliary bit at the
original vertices and choose `alpha_s=0`. All local formulas, masks, graph
checks and the hash test pass.

Conversely, any accepted witness selects one satisfying local clause assignment
per original layer. Graph compatibility makes these assignments mutually
consistent, so they combine to a satisfying assignment for every clause of
`F`. The sentinel adds no clause constraint and cannot create compatibility
between inconsistent original vertices. Thus acceptance implies that `F` is
satisfiable.

The construction has `O(t)` vertices, `O(t^2)` possible edges and a linear-width
seed. Its explicit encodings and masks have polynomial size and are produced
in polynomial time. Together with the verifier's polynomial-time membership
in NP and the standard NP-completeness of 3SAT, this proves the result.

Requiring rank one does not weaken membership: it is a polynomial-time check
on the width-one matrix. The construction outputs only well-formed instances
in that slice. QED.

## 5. What this theorem does and does not remove

The old claim that nonzero hash width alone leaves deterministic NP-hardness
open was too broad. It is repaired by the explicit reduction above.

The hash is deliberately redundant on the reduction image. The theorem does
not prove that a seed which genuinely eliminates competing witnesses preserves
hardness, nor that the language stays NP-hard under a uniqueness promise.
Randomized Valiant--Vazirani-style isolation requires its own probability and
promise analysis.

The reduction selects a full-rank seed from the existing affine family. It does
not assert that conditioning the *sampling distribution* on full rank preserves
pairwise independence. No sampling assumption is used in the proof.

## 6. Verification

[tools/verify_layered_pinning.py](tools/verify_layered_pinning.py) includes a
zero-affine hash with positive width and a nonzero sentinel hash with forced
zero assignment, in addition to exhaustive finite pinning and extraction
checks. Those executions exercise the construction's mechanics. The many-one
reduction and its asymptotic scope are established by the proof above.

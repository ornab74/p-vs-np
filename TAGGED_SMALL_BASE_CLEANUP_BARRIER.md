# A Tiny Error from a Small Base Need Not Admit Small Exact Monotone Cleanup

## Purpose and scope

The previous [standalone repair lower bound](MONOCHROMATIC_NEGATIVE_CLEANUP_HARDNESS.md)
did not assume a small base circuit making the specified errors. This note
settles the **general-domain** version of that stronger question by an explicit
hard-slice padding construction. The starting ordinary circuit has one input
node and exponentially small error. Every exact ordinary monotone separator
still inherits the original hard pair's monotone circuit complexity.

Both lifted hard-side measures are uniform, both sides are antichains, and a
five-node robust CLO uses one rectangle with exponentially small locality.
Thus these conditions alone do not give a generic polynomial exact-cleanup
theorem. The construction changes the hard domain and its distribution. It
does **not** establish the same counterexample on the original CLIQUE hard
sets, and it does not prove an unrestricted Boolean circuit lower bound.
The construction is standard hard-slice padding written out with the exact
oracle, probability, and source-counting contracts; no novelty is claimed.

## 1. Lift an arbitrary monotone hard pair

Let nonempty `U,V subseteq {0,1}^m` be separately antichains, with no `u in U`
and `v in V` satisfying `u<=v`. Choose an integer `t>=1`.

For `z in {0,1}^t`, encode each bit by one of the two distinct pairs `10,01`.
Call this `2t`-bit encoding `a(z)`. Its codewords all have Hamming weight `t`
and are pairwise incomparable. Let `z_0=0^t`.

The lifted input has the form

```text
(x,a,e,h) in {0,1}^W,   W=m+2t+2.
```

Here `x` is the original payload and `e,h` are two new ordinary input bits.
Define one positive and one negative copy for each tag:

```text
u_z = (u,a(z), 1[z!=z_0], 1[z=z_0])  for u in U,
v_z = (v,a(z), 0,           1[z=z_0])  for v in V.
```

Let `U'={u_z}` and `V'={v_z}` and use the uniform measure on each set. In
particular,

```text
|U'|=2^t |U|,   |V'|=2^t |V|.
```

The codeword distinguishes every tag, so these counts have no multiplicities.
For distinct tags, incomparability follows from their encoded tag coordinates.
Within one tag, the original antichains imply separate antichains. A positive
cannot lie below a negative: at the hard tag this follows from the payload
condition, and at any other common tag the positive has `e=1` while the
negative has `e=0`. Thus the lifted hard pair is monotonically separable.

Define the hard slice

```text
U_0={u_z0 : u in U},   V_0={v_z0 : v in V},
epsilon=2^(-t).
```

Each slice has probability exactly `epsilon` in its own normalized hard side.
These are uniform measures on the specified hard sets, not uniform sampling
from the entire Boolean cube.

## 2. A one-node base and a five-node robust CLO

The base circuit is the single input source

```text
C_base(x,a,e,h)=e.
```

It rejects every negative. It accepts exactly the positives outside `U_0`.
Its false-negative probability is `epsilon`, its false-positive probability is
zero, and its total conditional error is `epsilon`. Equal-prior classification
error would be `epsilon/2`.

For a single oracle with promise rectangle `U_0 x V_0`, use

```text
D(x,a,e,h,y) = e OR (h AND y).
```

There are exactly five nodes: the sources `e,h,y`, one AND, and one OR.
Unused input coordinates do not require source nodes under the repository's
source-counting convention.

At an easy positive, `e=1`. At a hard positive, `h=1` and the oracle is forced
to one. At an easy negative, `e=h=0`. At a hard negative, `e=0,h=1` and the
oracle is forced to zero. This proves robustness under every admissible total
monotone oracle implementation.

The contract is nonvacuous. Any total monotone separator `f(x)` of the original
hard pair supplies an admissible implementation ignoring the other input bits.
Such a separator exists, for example the upward closure of `U`.

The single rectangle satisfies `A_1` and has exact locality

```text
mu = Pr_U'[U_0] Pr_V'[V_0] = epsilon^2 = 4^(-t).
```

Separate antichains ensure that forced closures do not enlarge either promise
side. Fixing `y=0` gives the base after constant propagation. Fixing `y=1`
accepts every positive and has false positives exactly `V_0`. Both constants
therefore have total error `epsilon`. The probability-weighted minimum cover
also costs `epsilon`, attaining the one-rectangle square-root fixing bound.

## 3. Exact monotone complexity is preserved within four nodes

Let `L(U,V)` be the minimum node count of an ordinary monotone circuit
separating the indicated pair; sources count toward size.

### Theorem

```text
L(U,V) <= L(U',V') <= L(U,V)+4.
```

### Lower bound by restriction

Given any ordinary monotone separator `F` of `U',V'`, fix

```text
a=a(z_0),   e=0,   h=1.
```

Every original positive maps to its hard positive copy, and every original
negative maps to its hard negative copy. The restricted circuit separates
`U,V`. Replacing input sources by constants and merging repeated sources
cannot increase node count. This applies to arbitrary shared DAGs and to
circuits redesigned from scratch; no literal-repair architecture is assumed.

### Upper bound

Take an optimal original separator `f(x)` and form

```text
F(x,a,e,h)=e OR (h AND f(x)).
```

It separates every lifted hard input. Adding the two new ordinary sources and
the two binary gates costs at most four nodes. The tag coordinates are unused.
This proves both bounds. QED.

In particular, permitting a cleanup to exploit the supplied base, share
arbitrary gates, or choose a different exact separator does not evade the lower
bound. If a construction retains the base and adds `r` nodes, its final size
is at most `r+1`, so exactness requires `r+1>=L(U,V)`. The claim here is a
circuit-size obstruction, independently of whether a cleanup algorithm can
find the circuit.

## 4. An exponentially accurate small base with hard exact cleanup

Use the source CLIQUE pair on `n` vertices:

```text
m=binom(n,2),
U={pure k-cliques},
V={complete graphs with exactly k-1 nonempty parts}.
```

The two original hard sides are antichains. The uniform negative graph measure
is the source measure induced by uniform surjective colorings, since each
partition into exactly `k-1` parts has the same number of color labels.

[Krajicek--Oliveira, Theorem 2](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2)
with no oracles gives

```text
L(U,V) >= n^{Omega(sqrt(k))},   5<=k<=n^(1/4),
```

in the stated asymptotic source regime. Now take `t=m`. The lifted input width
and error are

```text
W=3m+2,
epsilon=2^(-m)=2^(-(W-2)/3),
mu=4^(-m)=2^(-2(W-2)/3).
```

For the growing family `n=(2r)^4,k=r,r>=5`, the exact separator lower bound is
superpolynomial in `W`, while the supplied base still has one node and the
robust outer CLO still has five. All hard-side weights are positive and
uniform, and the oracle count and positive overlap are both one.

Thus there is no general theorem bounding exact ordinary monotone cleanup
size by a polynomial in input width and base size merely because the total
conditional error is exponentially small. The same example rules out a
generic exact monotone simulation based only on small outer size, one oracle,
separate antichains, and exponentially small product locality.

There is no contradiction with the source CLIQUE CLO lower bound: the lifted
sets and their distribution are different. The known source structure is an
essential hypothesis, rather than something supplied by antichains alone.

## 5. Relationship to the remaining source-domain question

This construction supplies the cheap base missing from the earlier standalone
counterexamples, but it does so on a new tagged domain. It therefore refutes
the generic supplied-small-base cleanup claim while leaving the original
source-domain question to its own arguments.

On the source positives, vertex permutations act transitively. The new
[one-sided symmetry theorem](ONE_SIDED_SYMMETRY_CLEANUP.md) can amplify a
false-positive-free base accepting a noticeable fraction of those positives.
The tagged construction does not supply that transitive action on its lifted
positive domain. Source distributional lower bounds and orbitwise conditions
must also be checked on their specified distributions.

These distinctions prevent moving a conclusion about a general tagged hard
pair back to the original CLIQUE measure, or claiming a general Boolean
circuit lower bound from a monotone one.

## 6. Finite verification

`tools/verify_tagged_small_base.py` constructs the actual five-node CLO, checks
its robust contract and separate antichains, computes exact uniform locality
and both constant-fixing errors, and checks its minimum-cover certificate.
The tests include generic small hard pairs and source CLIQUE pairs.

The verifier also constructs ordinary lifted separators and restricts them
back to the original payload. It compares the restricted DAG with the original
function on every payload input for the generic small pairs and graph cases
with `n<=5`; the graph cases with `n=6` check their original hard inputs. It
also verifies the four-node size overhead and the exact hard-slice projection.
Large-parameter checks construct only the five-node DAG and verify width and
exponent arithmetic; they do not enumerate enormous tagged domains.

The asymptotic hardness follows from the restriction and the cited theorem.
Finite tests do not establish an unrestricted separation or enumerate every
possible repair circuit.

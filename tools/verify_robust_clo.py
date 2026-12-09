#!/usr/bin/env python3
"""Exact finite robust-CLO checking, certificates, and countermodels.

Inputs are explicit finite hard sets, oracle rectangles, and a supplied monotone
DAG. This validates that representation; it does not synthesize a small circuit
or enumerate exponentially large hard sets efficiently from a succinct input.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Iterable


def below(a: int, b: int) -> bool:
    return a & b == a


@dataclass(frozen=True)
class Rectangle:
    positive: frozenset[int]
    negative: frozenset[int]


@dataclass(frozen=True)
class Node:
    kind: str
    args: tuple[int, ...]


@dataclass(frozen=True)
class Circuit:
    width: int
    oracle_count: int
    nodes: tuple[Node, ...]
    root: int

    def values(self, point: int, oracle_values: tuple[int, ...]) -> tuple[int, ...]:
        values = []
        for node in self.nodes:
            if node.kind == "input":
                value = (point >> node.args[0]) & 1
            elif node.kind == "oracle":
                value = oracle_values[node.args[0]]
            elif node.kind == "constant":
                value = node.args[0]
            elif node.kind == "and":
                value = values[node.args[0]] & values[node.args[1]]
            elif node.kind == "or":
                value = values[node.args[0]] | values[node.args[1]]
            else:
                raise ValueError(f"Unsupported nonmonotone node: {node.kind}")
            values.append(value)
        return tuple(values)


@dataclass(frozen=True)
class Label:
    positive: frozenset[int]
    negative: frozenset[int]


@dataclass(frozen=True)
class ExtremalOracle:
    rectangle: Rectangle
    mode: str

    def __call__(self, point: int) -> int:
        if self.mode == "lower":
            return int(any(below(u, point) for u in self.rectangle.positive))
        if self.mode == "upper":
            return int(not any(below(point, v) for v in self.rectangle.negative))
        raise ValueError(f"Unknown extremum: {self.mode}")


@dataclass(frozen=True)
class Failure:
    point: int
    expected: int
    actual: int
    mode: str
    oracle_values: tuple[int, ...]

    def countermodel(self, rectangles: tuple[Rectangle, ...]) -> tuple[ExtremalOracle, ...]:
        """Compact total monotone functions, not just one input's bit choices."""
        return tuple(ExtremalOracle(rectangle, self.mode) for rectangle in rectangles)


@dataclass(frozen=True)
class AuditResult:
    robust: bool
    labels: tuple[Label, ...]
    failure: Failure | None


def require(condition: bool, message: str) -> None:
    # Public checker validation remains active even if Python assertions are off.
    if not condition:
        raise ValueError(message)


def validate(
    circuit: Circuit, positive: frozenset[int], negative: frozenset[int],
    rectangles: tuple[Rectangle, ...],
) -> None:
    require(circuit.width >= 0 and circuit.oracle_count >= 0, "Negative width or oracle count")
    require(circuit.oracle_count == len(rectangles), "Oracle count mismatch")
    require(bool(circuit.nodes) and 0 <= circuit.root < len(circuit.nodes), "Invalid root")
    require(all(isinstance(x, int) and 0 <= x < (1 << circuit.width)
                for x in positive | negative), "Hard input is outside the cube")
    require(not any(below(u, v) for u in positive for v in negative),
            "Hard sets are not monotonically separable")
    for rectangle in rectangles:
        require(rectangle.positive <= positive and rectangle.negative <= negative,
                "Oracle promises must lie in the hard sets")
        require(not any(below(u, v) for u in rectangle.positive for v in rectangle.negative),
                "Oracle promises have no monotone interpretation")
    for index, node in enumerate(circuit.nodes):
        if node.kind == "input":
            require(len(node.args) == 1 and 0 <= node.args[0] < circuit.width, "Invalid input node")
        elif node.kind == "oracle":
            require(len(node.args) == 1 and 0 <= node.args[0] < len(rectangles), "Invalid oracle node")
        elif node.kind == "constant":
            require(len(node.args) == 1 and node.args[0] in (0, 1), "Invalid constant")
        elif node.kind in {"and", "or"}:
            require(len(node.args) == 2 and all(0 <= child < index for child in node.args),
                    "Nodes must be in acyclic topological order")
        else:
            raise ValueError(f"Circuit is not monotone: {node.kind}")


def oracle_values(point: int, rectangles: tuple[Rectangle, ...], mode: str) -> tuple[int, ...]:
    return tuple(ExtremalOracle(rectangle, mode)(point) for rectangle in rectangles)


def audit(
    circuit: Circuit, positive: frozenset[int], negative: frozenset[int],
    rectangles: tuple[Rectangle, ...],
) -> AuditResult:
    """Necessary and sufficient test; at most one DAG evaluation per hard input."""
    validate(circuit, positive, negative, rectangles)
    positive_labels = [set() for _ in circuit.nodes]
    negative_labels = [set() for _ in circuit.nodes]
    failure = None
    for points, desired, mode in ((positive, 1, "lower"), (negative, 0, "upper")):
        for point in sorted(points):
            ys = oracle_values(point, rectangles, mode)
            values = circuit.values(point, ys)
            for index, value in enumerate(values):
                if desired == 1 and value == 1:
                    positive_labels[index].add(point)
                if desired == 0 and value == 0:
                    negative_labels[index].add(point)
            if failure is None and values[circuit.root] != desired:
                failure = Failure(point, desired, values[circuit.root], mode, ys)
    labels = tuple(Label(frozenset(p), frozenset(n))
                   for p, n in zip(positive_labels, negative_labels, strict=True))
    return AuditResult(failure is None, labels, failure)


def check_certificate(
    circuit: Circuit, positive: frozenset[int], negative: frozenset[int],
    rectangles: tuple[Rectangle, ...], labels: tuple[Label, ...],
    *, literal_promises: bool = False,
) -> None:
    """Check sound local labels; closure mode is also complete on general domains.

    literal_promises=True checks the older sufficient condition. It is complete
    when each hard side is an antichain, including the source CLIQUE domains.
    Closure labels do not change the rectangles used for locality or overlap.
    """
    validate(circuit, positive, negative, rectangles)
    require(len(labels) == len(circuit.nodes), "One label is required per DAG node")
    require(labels[circuit.root] == Label(positive, negative), "Root does not certify every hard input")
    for index, (node, label) in enumerate(zip(circuit.nodes, labels, strict=True)):
        p, n = label.positive, label.negative
        require(p <= positive and n <= negative, f"Label {index} leaves the hard domain")
        if node.kind == "input":
            bit = 1 << node.args[0]
            require(all(u & bit for u in p) and all(not (v & bit) for v in n),
                    f"Invalid input guarantee at node {index}")
        elif node.kind == "oracle":
            rectangle = rectangles[node.args[0]]
            if literal_promises:
                forced_p, forced_n = rectangle.positive, rectangle.negative
            else:
                forced_p = frozenset(u for u in positive if ExtremalOracle(rectangle, "lower")(u))
                forced_n = frozenset(v for v in negative if not ExtremalOracle(rectangle, "upper")(v))
            require(p <= forced_p and n <= forced_n, f"Invalid oracle guarantee at node {index}")
        elif node.kind == "constant":
            require(not (p if node.args[0] == 0 else n), f"Invalid constant guarantee at node {index}")
        else:
            left, right = (labels[child] for child in node.args)
            if node.kind == "or":
                ok = p <= left.positive | right.positive and n <= left.negative & right.negative
            else:
                ok = p <= left.positive & right.positive and n <= left.negative | right.negative
            require(ok, f"Invalid {node.kind} guarantee at node {index}")


def all_subsets(points: frozenset[int]) -> Iterable[frozenset[int]]:
    ordered = sorted(points)
    for bits in range(1 << len(ordered)):
        yield frozenset(point for i, point in enumerate(ordered) if bits & (1 << i))


def monotone_tables(width: int) -> list[int]:
    tables = []
    for table in range(1 << (1 << width)):
        if all(not ((table >> x) & 1) or ((table >> (x | (1 << i))) & 1)
               for x in range(1 << width) for i in range(width) if not x & (1 << i)):
            tables.append(table)
    return tables


def dnf_circuit(width: int, oracle_count: int, table: int) -> Circuit:
    """Small-test construction only: synthesize the full table's monotone DNF."""
    variable_count = width + oracle_count
    nodes = [Node("input", (i,)) for i in range(width)]
    nodes += [Node("oracle", (i,)) for i in range(oracle_count)]

    def combine(kind: str, children: list[int]) -> int:
        if not children:
            nodes.append(Node("constant", (int(kind == "and"),)))
            return len(nodes) - 1
        result = children[0]
        for child in children[1:]:
            nodes.append(Node(kind, (result, child)))
            result = len(nodes) - 1
        return result

    terms = []
    for point in range(1 << variable_count):
        if not ((table >> point) & 1):
            continue
        if any(((table >> (point ^ (1 << i))) & 1)
               for i in range(variable_count) if point & (1 << i)):
            continue
        terms.append(combine("and", [i for i in range(variable_count) if point & (1 << i)]))
    root = combine("or", terms)
    return Circuit(width, oracle_count, tuple(nodes), root)


def globally_robust(
    table: int, width: int, positive: frozenset[int], negative: frozenset[int],
    rectangles: tuple[Rectangle, ...], all_monotone: list[int],
) -> bool:
    """Independent brute force over entire oracle functions on the full cube."""
    admissible = [
        [f for f in all_monotone
         if all((f >> u) & 1 for u in r.positive)
         and all(not ((f >> v) & 1) for v in r.negative)]
        for r in rectangles
    ]
    assert all(admissible)
    for functions in product(*admissible):
        for points, desired in ((positive, 1), (negative, 0)):
            for point in points:
                extended = point | sum(((f >> point) & 1) << (width + j)
                                       for j, f in enumerate(functions))
                if ((table >> extended) & 1) != desired:
                    return False
    return True


def inspect_result(circuit, positive, negative, rectangles, result):
    if result.robust:
        check_certificate(circuit, positive, negative, rectangles, result.labels)
        return
    assert result.failure is not None
    failure = result.failure
    functions = failure.countermodel(rectangles)
    for function, rectangle in zip(functions, rectangles, strict=True):
        assert all(function(u) == 1 for u in rectangle.positive)
        assert all(function(v) == 0 for v in rectangle.negative)
        assert all(function(x) <= function(x | (1 << i))
                   for x in range(1 << circuit.width) for i in range(circuit.width))
    ys = tuple(function(failure.point) for function in functions)
    assert ys == failure.oracle_values
    assert circuit.values(failure.point, ys)[circuit.root] == failure.actual != failure.expected
    try:
        check_certificate(circuit, positive, negative, rectangles, result.labels)
    except ValueError:
        pass
    else:
        raise AssertionError("A failing root was accepted as a certificate")


def exhaustive_one_oracle() -> tuple[int, int, int]:
    width = 2
    functions = monotone_tables(width)
    outers = [(table, dnf_circuit(width, 1, table)) for table in monotone_tables(width + 1)]
    assert len(functions) == 6 and len(outers) == 20
    targets = cases = robust_cases = 0
    for labels in product(range(3), repeat=1 << width):
        positive = frozenset(x for x, label in enumerate(labels) if label == 1)
        negative = frozenset(x for x, label in enumerate(labels) if label == 2)
        if not positive or not negative or any(below(u, v) for u in positive for v in negative):
            continue
        targets += 1
        for p, n in product(all_subsets(positive), all_subsets(negative)):
            rectangles = (Rectangle(p, n),)
            for table, circuit in outers:
                result = audit(circuit, positive, negative, rectangles)
                assert result.robust == globally_robust(table, width, positive, negative, rectangles, functions)
                inspect_result(circuit, positive, negative, rectangles, result)
                robust_cases += int(result.robust)
                cases += 1
    assert targets == 21 and cases == 3440
    return targets, cases, robust_cases


def exhaustive_two_oracles() -> tuple[int, int]:
    width = 2
    positive, negative = frozenset({1, 2}), frozenset({0})
    options = [Rectangle(p, n) for p, n in product(all_subsets(positive), all_subsets(negative))]
    functions = monotone_tables(width)
    outers = [(table, dnf_circuit(width, 2, table)) for table in monotone_tables(width + 2)]
    assert len(outers) == 168
    cases = robust_cases = 0
    for rectangles in product(options, repeat=2):
        for table, circuit in outers:
            result = audit(circuit, positive, negative, rectangles)
            assert result.robust == globally_robust(table, width, positive, negative, rectangles, functions)
            inspect_result(circuit, positive, negative, rectangles, result)
            robust_cases += int(result.robust)
            cases += 1
    assert cases == 10752
    return cases, robust_cases


def closure_and_rejection_regressions() -> int:
    leaf = Circuit(2, 1, (Node("oracle", (0,)),), 0)
    cases = (
        (frozenset({1, 3}), frozenset({0}), (Rectangle(frozenset({1}), frozenset({0})),)),
        (frozenset({3}), frozenset({0, 1}), (Rectangle(frozenset({3}), frozenset({1})),)),
    )
    for positive, negative, rectangles in cases:
        result = audit(leaf, positive, negative, rectangles)
        assert result.robust
        check_certificate(leaf, positive, negative, rectangles, result.labels)
        try:
            check_certificate(leaf, positive, negative, rectangles, result.labels, literal_promises=True)
        except ValueError:
            pass
        else:
            raise AssertionError("Literal-only leaf labels unexpectedly proved closure example")

    # A correct outer circuit does not make arbitrary internal guarantees valid.
    positive, negative = frozenset({1, 2}), frozenset({0})
    rectangles = (Rectangle(frozenset({1}), frozenset({0})),)
    circuit = Circuit(2, 1, (Node("input", (1,)), Node("oracle", (0,)), Node("or", (0, 1))), 2)
    result = audit(circuit, positive, negative, rectangles)
    assert result.robust
    bad_labels = list(result.labels)
    bad_labels[1] = Label(positive, negative)
    try:
        check_certificate(circuit, positive, negative, rectangles, tuple(bad_labels))
    except ValueError as error:
        assert "oracle" in str(error)
    else:
        raise AssertionError("Unsupported oracle-leaf guarantee was accepted")

    for invalid in (
        Circuit(2, 1, (Node("oracle", (0,)), Node("not", (0,))), 1),
        Circuit(2, 1, (Node("and", (0, 0)),), 0),
    ):
        try:
            audit(invalid, positive, negative, rectangles)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid circuit was accepted")
    return 5


def clique_antichain_checks() -> int:
    n, k = 4, 3
    edges = tuple(combinations(range(n), 2))
    positive = frozenset(
        sum(1 << i for i, edge in enumerate(edges) if set(edge) <= set(b))
        for b in combinations(range(n), k)
    )
    negative = frozenset(
        sum(1 << i for i, (a, b) in enumerate(edges) if coloring[a] != coloring[b])
        for coloring in product(range(k - 1), repeat=n) if len(set(coloring)) == k - 1
    )
    domain = positive | negative
    assert len(positive) == 4 and len(negative) == 7
    assert not any(a != b and below(a, b) for a in domain for b in domain)
    leaf = Circuit(len(edges), 1, (Node("oracle", (0,)),), 0)
    count = 0
    for p, v in product(all_subsets(positive), all_subsets(negative)):
        rectangle = Rectangle(p, v)
        result = audit(leaf, positive, negative, (rectangle,))
        assert result.robust == (p == positive and v == negative)
        assert result.labels[0] == Label(p, v)
        # The source's single worst interpretation extends to a total function.
        ones = p | (negative - v)
        fstar = lambda x: int(any(below(a, x) for a in ones))
        assert all(fstar(x) == int(x in ones) for x in domain)
        assert all(fstar(u) == ExtremalOracle(rectangle, "lower")(u) for u in positive)
        assert all(fstar(x) == ExtremalOracle(rectangle, "upper")(x) for x in negative)
        if result.robust:
            check_certificate(leaf, positive, negative, (rectangle,), result.labels, literal_promises=True)
        count += 1
    assert count == 2048
    return count


def main() -> None:
    targets, one, one_robust = exhaustive_one_oracle()
    two, two_robust = exhaustive_two_oracles()
    regression_count = closure_and_rejection_regressions()
    clique_rectangles = clique_antichain_checks()
    print(f"one-oracle exhaustive comparisons: targets={targets}, cases={one}, robust={one_robust}")
    print(f"two-oracle exhaustive comparisons: cases={two}, robust={two_robust}")
    print(f"full global monotone-oracle enumeration agrees in all {one+two} cases")
    print("every failed case returned admissible total monotone countermodel functions")
    print(f"closure/invalid-certificate/invalid-circuit regressions: {regression_count}")
    print(f"surjective CLIQUE antichain rectangles checked: {clique_rectangles}")
    print("robust CLO characterization and complete finite certificates: PASS")
    print("Scope: checking supplied finite representations, not unrestricted circuit synthesis.")


if __name__ == "__main__":
    main()

"""Gurobi-shaped facade over OR-Tools' SCIP MPSolver backend.

Only the small API surface used by :mod:`mapbuf.static_dfg.optimizer` is
implemented.
"""

from __future__ import annotations

from types import SimpleNamespace

from ortools.linear_solver import pywraplp


class GRB:
    BINARY = "Binary"
    INTEGER = "Integer"
    CONTINUOUS = "Continuous"
    MINIMIZE = 1
    OPTIMAL = 1
    TIME_LIMIT = 2
    INFEASIBLE = 3


class _Params:
    def __init__(self) -> None:
        self.OutputFlag = 0
        self.Threads = 1
        self.Seed = 0
        self.TimeLimit: float | None = None


class Model:
    def __init__(self, name: str):
        solver = pywraplp.Solver.CreateSolver("SCIP")
        if solver is None:
            raise RuntimeError("OR-Tools was built without the SCIP MPSolver backend")
        self.solver = solver
        self.solver.SetSolverSpecificParametersAsString(
            "display/verblevel = 0\n"
        )
        self.Params = _Params()
        self.Status = 0
        self.SolCount = 0
        self._name = name
        self._variables: list[pywraplp.Variable] = []
        self._solution_values: dict[pywraplp.Variable, float] = {}
        self._constraint_names: dict[str, int] = {}

    def addVar(self, *, vtype: str, lb=0, ub=None, name: str):
        upper = self.solver.infinity() if ub is None else ub
        if vtype == GRB.BINARY:
            variable = self.solver.BoolVar(name)
        elif vtype == GRB.INTEGER:
            variable = self.solver.IntVar(lb, upper, name)
        elif vtype == GRB.CONTINUOUS:
            variable = self.solver.NumVar(lb, upper, name)
        else:
            raise ValueError(f"unsupported OR-Tools variable type {vtype}")
        self._variables.append(variable)
        return variable

    def addConstr(self, constraint, name: str | None = None):
        if name is not None:
            count = self._constraint_names.get(name, 0)
            self._constraint_names[name] = count + 1
            if count:
                name = f"{name}_{count}"
        return self.solver.Add(constraint, name or "")

    def setObjective(self, expression, sense: int):
        objective = self.solver.Objective()
        objective.Clear()
        if sense == GRB.MINIMIZE:
            self.solver.Minimize(expression)
        else:
            self.solver.Maximize(expression)

    def value(self, variable) -> float:
        return self._solution_values[variable]

    def optimize(self):
        if self.Params.OutputFlag:
            self.solver.EnableOutput()
        else:
            self.solver.SuppressOutput()
        self.solver.SetNumThreads(self.Params.Threads)
        self.solver.SetSolverSpecificParametersAsString(
            "\n".join((
                f"randomization/randomseedshift = {self.Params.Seed}",
                f"randomization/permutationseed = {self.Params.Seed}",
                f"randomization/lpseed = {self.Params.Seed}",
            ))
        )
        if self.Params.TimeLimit is not None:
            self.solver.SetTimeLimit(round(1000 * self.Params.TimeLimit))
        status = self.solver.Solve()
        if status == pywraplp.Solver.OPTIMAL:
            self.Status, self.SolCount = GRB.OPTIMAL, 1
        elif status == pywraplp.Solver.FEASIBLE:
            self.Status, self.SolCount = GRB.TIME_LIMIT, 1
        elif status == pywraplp.Solver.INFEASIBLE:
            self.Status, self.SolCount = GRB.INFEASIBLE, 0
        else:
            self.Status, self.SolCount = GRB.TIME_LIMIT, 0

        if self.SolCount:
            self._solution_values = {
                variable: float(variable.solution_value())
                for variable in self._variables
            }

    def computeIIS(self):
        # MPSolver does not expose SCIP's IIS facility.
        return None


def quicksum(values):
    return sum(values, 0.0)


gp = SimpleNamespace(Model=Model, quicksum=quicksum)

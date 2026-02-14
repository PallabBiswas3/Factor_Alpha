import cvxpy as cp


def optimizer(score, cov, prev_weights=None, max_turnover=0.2):

    n = len(score)
    w = cp.Variable(n)

    score = score.reshape(-1)

    risk = cp.quad_form(w, cov)
    ret = score @ w

    objective = cp.Maximize(ret - 0.5 * risk)

    constraints = [
        cp.sum(w) == 0,
        cp.norm(w, 1) <= 1.0,  # <-- CHANGE HERE
    ]

    if prev_weights is not None:
        constraints.append(cp.norm(w - prev_weights, 1) <= max_turnover)

    problem = cp.Problem(objective, constraints)

    problem.solve(solver=cp.CLARABEL)

    return w.value, problem.status

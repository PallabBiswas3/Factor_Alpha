import statsmodels.api as sm


def cross_section_regress(returns, factor_matrix):
    # returns: pd.Series for a single date; factor_matrix: pd.DataFrame
    X = factor_matrix.loc[returns.index]
    X = sm.add_constant(X)
    model = sm.OLS(returns.values, X.values).fit()
    return model

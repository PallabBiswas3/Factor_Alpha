import numpy as np


def information_ratio(returns):

    returns = returns.dropna()

    if returns.std() == 0:
        return 0

    return (returns.mean() / returns.std()) * np.sqrt(252)

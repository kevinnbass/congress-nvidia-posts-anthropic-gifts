"""Statistical methods and numerical checks for the member-level study."""
import math
from collections import Counter
from functools import lru_cache

import numpy as np

Z95 = 1.959963984540054
SEED = 20261204
SHUFFLES = 10_000
OR_METHOD = "Sample odds ratio and Woolf 95% interval; add 0.5 to all cells if any zero; two-sided Fisher exact on original cells"


def p_normal(z):
    return math.erfc(abs(z) / math.sqrt(2))


def ratio_interval(beta, se):
    return tuple(math.exp(max(-745, min(709, x))) for x in
                 (beta, beta - Z95 * se, beta + Z95 * se))


def table(exposed, outcome):
    n = len(outcome)
    a = int(np.count_nonzero(exposed & outcome))
    b = int(np.count_nonzero(exposed)) - a
    c = int(np.count_nonzero(outcome)) - a
    return a, b, c, n - a - b - c


def odds(cells):
    a, b, c, d = cells
    if not (a + b and c + d and a + c and b + d):
        return None, None, None
    correction = 0.5 if not min(cells) else 0.0
    a, b, c, d = (cell + correction for cell in cells)
    return ratio_interval(math.log(a * d / (b * c)), math.sqrt(1/a + 1/b + 1/c + 1/d))


@lru_cache(maxsize=512)
def fisher_distribution(n, exposed, outcomes):
    start = max(0, exposed + outcomes - n)
    stop = min(exposed, outcomes)
    probabilities = [math.comb(exposed, a) * math.comb(n - exposed, outcomes - a)
                     for a in range(start, stop + 1)]
    denominator = math.comb(n, outcomes)
    # The numerators are integers with a common denominator, so equally likely
    # tables are included exactly in the two-sided tail.
    sorted_probs = sorted(probabilities)
    cumulative = {}
    running = 0
    for mass in sorted_probs:
        running += mass
        cumulative[mass] = running / denominator
    return tuple(cumulative[mass] for mass in probabilities), start


def fisher(cells):
    a, b, c, d = cells
    if not sum(cells):
        return None
    tails, start = fisher_distribution(sum(cells), a + b, a + c)
    return tails[a - start]


def odds_fields(cells):
    a, b, c, d = cells
    estimate, lo, hi = odds(cells)
    return dict(exposed_case=a, exposed_noncase=b, unexposed_case=c, unexposed_noncase=d,
                odds_ratio=estimate, ci_low=lo, ci_high=hi, fisher_p=fisher(cells),
                status=("no observations" if not sum(cells) else "constant exposure or outcome"
                        if estimate is None else "Haldane-corrected" if not min(cells) else "estimated"),
                method=OR_METHOD)


def expected_joint(cells, ratio):
    a, b, c, d = cells
    n, exposed, cases = sum(cells), a + b, a + c
    low, high = max(0, exposed + cases - n), min(exposed, cases)
    # With the margins fixed, ad/(bc) increases strictly over the feasible a.
    for _ in range(55):
        midpoint = (low + high) / 2
        other = n - exposed - cases + midpoint
        if midpoint * other > ratio * (exposed - midpoint) * (cases - midpoint):
            high = midpoint
        else:
            low = midpoint
    fit = (low + high) / 2
    variance = 1 / sum(1 / max(c, 1e-14) for c in
                       (fit, exposed - fit, cases - fit, n - exposed - cases + fit))
    return fit, variance


def mh_fields(strata):
    informative = {party: cells for party, cells in strata.items()
                   if odds(cells)[0] is not None}
    numer = denom = first = middle = last = 0.0
    for a, b, c, d in informative.values():
        n = a + b + c + d
        r, s = a*d/n, b*c/n
        p, q = (a+d)/n, (b+c)/n
        numer += r
        denom += s
        first += p*r
        middle += p*s + q*r
        last += q*s
    odds_ratio = lo = hi = bd_stat = bd_p = None
    bd_strata = "D,R"
    if numer and denom:
        odds_ratio, lo, hi = ratio_interval(
            math.log(numer / denom),
            math.sqrt((first/numer**2 + middle/(numer*denom) + last/denom**2)/2))
    if all(party in informative for party in bd_strata.split(",")):
        major = [informative["D"], informative["R"]]
        major_num = sum(a*d/(a+b+c+d) for a,b,c,d in major)
        major_den = sum(b*c/(a+b+c+d) for a,b,c,d in major)
        if major_num and major_den:
            fit = [expected_joint(cells, major_num/major_den) for cells in major]
            residuals = [cell[0] - fitted[0] for cell, fitted in zip(major, fit)]
            variances = [fitted[1] for fitted in fit]
            bd_stat = max(0, sum(r*r/v for r, v in zip(residuals, variances))
                          - sum(residuals)**2/sum(variances))
            bd_p = p_normal(math.sqrt(bd_stat))
    return dict(odds_ratio=odds_ratio, ci_low=lo, ci_high=hi, interaction_stat=bd_stat,
                interaction_p=bd_p, interaction_strata=bd_strata,
                informative_parties=",".join(informative),
                informative_n=sum(sum(t) for t in informative.values()),
                party_cell_counts=" / ".join(f"{p}={','.join(map(str, t))}" for p, t in strata.items()),
                status=("estimated" if odds_ratio is not None else "common ratio not estimable at the boundary"),
                method="Mantel–Haenszel common odds ratio with Robins–Breslow–Greenland 95% interval; "
                       "Tarone-adjusted Breslow–Day test for D/R heterogeneity (asymptotic, use caution with sparse cells)")


def rank_vectors(values):
    """Average tied ranks, centered and scaled to unit Euclidean norm."""
    values = np.asarray(values)
    order = np.argsort(values, kind="stable")
    ranks = np.empty(len(values), dtype=float)
    if not len(ranks):
        return ranks, False
    edges = np.r_[0, np.flatnonzero(np.diff(values[order])) + 1, len(values)]
    ranks[order] = np.repeat((edges[:-1] + edges[1:] - len(values)) / 2, np.diff(edges))
    norm = np.linalg.norm(ranks)
    return (ranks/norm, True) if norm > 0 else (ranks, False)


class Permutations:
    """Shared, seeded permutations for identical cohort sizes and rank patterns."""

    def __init__(self, n):
        self.n = n
        self.indices = None
        self.cache = {}

    def correlate(self, x, y):
        left, valid_left = rank_vectors(x)
        right, valid_right = rank_vectors(y)
        if self.n < 2 or not (valid_left and valid_right):
            return None, None
        key = (left.tobytes(), right.tobytes())
        if key in self.cache:
            return self.cache[key]
        rho = float(np.clip(left @ right, -1, 1))
        if self.indices is None:
            rng = np.random.default_rng(SEED + self.n)
            matrix = np.broadcast_to(np.arange(self.n, dtype=np.int32), (SHUFFLES, self.n))
            self.indices = rng.permuted(matrix, axis=1)
        # Subtract the most common rank. Centered ranks of the other variable
        # sum to zero, so the usually large tied group contributes no work.
        ranks, counts = np.unique(right, return_counts=True)
        baseline = ranks[np.argmax(counts)]
        different = right != baseline
        permutations = np.einsum("i,ji->j", right[different] - baseline, left[self.indices[:, different]])
        exceed = np.count_nonzero(abs(permutations) >= abs(rho) - 1e-12)
        result = rho, (int(exceed) + 1)/(SHUFFLES + 1)
        self.cache[key] = result
        return result


def wilson(cases, n):
    if not n:
        return None, None
    p = cases/n
    k = Z95**2/n
    center = (p + k/2)/(1+k)
    radius = Z95*math.sqrt((p*(1-p) + k/4)/n)/(1+k)
    return max(0, center - radius), min(1, center + radius)


def cochran_armitage(tiers, cases):
    n, k = len(tiers), int(cases.sum())
    if n < 2 or not 0 < k < n:
        return None, None
    centered = tiers - tiers.mean()
    variance = k * (n-k)/(n*(n-1)) * (centered @ centered)
    if not variance:
        return None, None
    z = float(centered @ cases / math.sqrt(variance))
    return z, p_normal(z)


def sigmoid(eta):
    return np.exp(-np.logaddexp(0, -eta))


def logistic_state(x, y, beta, firth):
    eta = x @ beta
    p = sigmoid(eta)
    w = np.maximum(p * (1 - p), 1e-16)
    info = (x.T * w) @ x
    ll = float(y @ eta - np.logaddexp(0, eta).sum())
    residual = y - p
    if firth:
        sign, logdet = np.linalg.slogdet(info)
        if sign <= 0:
            raise np.linalg.LinAlgError("singular logistic information")
        ll += logdet / 2
        leverages = w * np.einsum("ij,ij->i", x, np.linalg.solve(info, x.T).T)
        residual = residual + leverages * (0.5 - p)
    return ll, x.T @ residual, info


FLOAT_EPS = np.finfo(float).eps
DISPERSION_GRID_SIZE = 12


def likelihood_noise(current, proposed, observations):
    # Allow for both the objective's magnitude and cancellation between sums
    # over the observations, especially in a small penalized log-likelihood.
    scale = max(64 * abs(current), 64 * abs(proposed), 8 * observations)
    return FLOAT_EPS * scale


def accepts_step(current, proposed, observations):
    return math.isfinite(proposed) and proposed >= current - likelihood_noise(current, proposed, observations)


def converged_step(beta, step):
    # Keep the coefficient accuracy target, allowing for representable steps.
    resolution = 32 * FLOAT_EPS * max(1.0, np.max(abs(beta)))
    return np.max(abs(step)) < max(1e-8, resolution)


def logistic_coefficient(beta, weights):
    """Evaluate a reported contrast down to the resolution of its terms."""
    coefficient = float(weights @ beta)
    resolution = 8 * FLOAT_EPS * max(1.0, float(abs(weights) @ abs(beta)))
    return 0.0 if abs(coefficient) <= resolution else coefficient


def firth_logistic_information(x, y, beta):
    increment = 1e-4
    directions = np.eye(len(beta)) * increment
    hessian = np.column_stack([
        (logistic_state(x, y, beta - direction, True)[1] -
         logistic_state(x, y, beta + direction, True)[1])/(2*increment)
        for direction in directions])
    return (hessian + hessian.T)/2


def fit_logistic(x, y, firth=False):
    beta = np.zeros(x.shape[1])
    for _ in range(180):
        ll, score, info = logistic_state(x, y, beta, firth)
        step = np.linalg.solve(info, score)
        if converged_step(beta, step):
            if not firth and (np.max(abs(beta)) > 19 or np.linalg.cond(info) > 1e10):
                raise ArithmeticError("possible separation")
            if firth:
                # Differentiate the adjusted score for penalized Wald intervals.
                info = firth_logistic_information(x, y, beta)
                # Finish with one Newton step on the adjusted score. This
                # removes residual Fisher-step error from small coefficients.
                proposal = beta + np.linalg.solve(info, score)
                proposed_ll = logistic_state(x, y, proposal, True)[0]
                if accepts_step(ll, proposed_ll, len(y)):
                    beta, ll = proposal, proposed_ll
                    info = firth_logistic_information(x, y, beta)
            # An exact null coefficient can retain a few floating-point bits.
            beta = np.where(abs(beta) <= 8 * FLOAT_EPS, 0.0, beta)
            return beta, np.linalg.inv(info), ll
        scale = 1.0
        while scale >= 1/65536:
            proposal = beta + scale * step
            if accepts_step(ll, logistic_state(x, y, proposal, firth)[0], len(y)):
                break
            scale /= 2
        if scale < 1/65536:
            raise ArithmeticError("logistic line search failed")
        beta = proposal
        if not firth and np.max(abs(beta)) > 25:
            raise ArithmeticError("possible separation")
    raise ArithmeticError("logistic failed to converge")


def count_state(x, y, beta, alpha, offsets):
    eta = x @ beta
    mu = np.exp(np.clip(eta, -100, 100))
    if alpha == 0:
        ll = float(y @ eta - mu.sum()) - offsets
    else:
        log_scale = np.log1p(alpha * mu)
        ll = float(y @ (eta - log_scale) - log_scale.sum()/alpha) + offsets
    variance_factor = 1 + alpha*mu
    individual_score = (y - mu)/variance_factor
    information = (x.T * (mu/variance_factor)) @ x
    return ll, x.T @ individual_score, information, individual_score


def count_offsets(frequencies, log_factorials, alpha):
    return math.fsum(freq * math.fsum(math.log1p(alpha*j) for j in range(int(count)))
                     for count, freq in frequencies) - log_factorials


def count_observed_information(x, y, beta, alpha):
    mu = np.exp(x @ beta)
    return (x.T * (mu * (1 + alpha*y)/(1 + alpha*mu)**2)) @ x


def fit_count(x, y, alpha, beta_start):
    beta = beta_start.copy()
    # Cache factorial terms and count multiplicities for the likelihood.
    frequencies = sorted(Counter(y).items())
    log_factorials = math.fsum(math.lgamma(count + 1)*freq for count, freq in frequencies)
    if alpha:
        offsets = count_offsets(frequencies, log_factorials, alpha)
    else:
        offsets = log_factorials
    for iteration in range(125):
        ll, score, info, residual = count_state(x, y, beta, alpha, offsets)
        # At high dispersion the Fisher step can crawl even for a well-defined
        # optimum. Use the objective's observed curvature when scoring is slow.
        curvature = count_observed_information(x, y, beta, alpha) if alpha and iteration >= 40 else info
        step = np.linalg.solve(curvature, score)
        if converged_step(beta, step):
            if np.max(abs(beta)) > 24 or np.linalg.cond(info) > 1e10:
                raise ArithmeticError("possible count separation")
            bread = np.linalg.inv(info)
            if alpha:
                cov = np.linalg.inv(count_observed_information(x, y, beta, alpha))
            else:
                meat = (x.T * (residual**2)) @ x
                cov = bread @ meat @ bread * (len(y)/(len(y) - len(beta)))
            return beta, cov, ll
        scale = 1.0
        while scale >= 1/65536:
            proposal = beta + scale*step
            if accepts_step(ll, count_state(x, y, proposal, alpha, offsets)[0], len(y)):
                break
            scale /= 2
        if scale < 1/65536 or np.max(abs(proposal)) > 30:
            raise ArithmeticError("count line search failed or separated")
        beta = proposal
    raise ArithmeticError("count model failed to converge")


def fit_poisson_firth(x, y):
    """Jeffreys-adjusted Poisson fit with a sandwich covariance at sparse boundaries."""
    beta = np.zeros(x.shape[1])
    beta[0] = np.log(y.mean())

    def state(value):
        eta = x @ value
        mu = np.exp(np.clip(eta, -100, 100))
        information = (x.T * mu) @ x
        inverse = np.linalg.inv(information)
        sign, logdet = np.linalg.slogdet(information)
        if sign <= 0:
            raise np.linalg.LinAlgError("singular adjusted Poisson information")
        leverage = mu * np.einsum("ij,ij->i", x, x @ inverse)
        residual = y - mu
        return float(y @ eta - mu.sum() + logdet/2), x.T @ (residual + leverage/2), inverse, residual

    for _ in range(160):
        ll, score, inverse, residual = state(beta)
        step = inverse @ score
        if converged_step(beta, step):
            h = 1e-4
            hessian = np.column_stack([
                (state(beta - v)[1] - state(beta + v)[1])/(2*h) for v in np.eye(len(beta))*h])
            bread = np.linalg.inv((hessian + hessian.T)/2)
            meat = (x.T * residual**2) @ x
            covariance = bread @ meat @ bread * (len(y)/(len(y) - len(beta)))
            return beta, covariance, ll
        fraction = 1.0
        while fraction >= 1/65536:
            proposal = beta + fraction*step
            if accepts_step(ll, state(proposal)[0], len(y)):
                break
            fraction /= 2
        if fraction < 1/65536:
            raise ArithmeticError("adjusted Poisson line search failed")
        beta = proposal
    raise ArithmeticError("adjusted Poisson failed to converge")


def empty_binary_cell(x, y, logistic):
    """A binary covariate can identify a group with only one response value."""
    for column in x.T[1:]:
        levels = np.unique(column)
        if len(levels) != 2:
            continue
        for value in levels:
            group = y[column == value]
            if not group.any() or (logistic and group.all()):
                return True
    return False


def count_likelihood_shift(y, mu, alpha, log_shift, eta_shift, frequencies):
    """Subtract two NB2 log-likelihoods before summing their contributions."""
    ratio_shift = math.expm1(log_shift)
    inverse_alpha = 1 / (alpha * (1 + ratio_shift))
    scaled = alpha * mu
    fraction = scaled / (1 + scaled)
    adjustment = np.log1p(fraction * np.expm1(log_shift + eta_shift))
    terms = y*eta_shift + inverse_alpha*ratio_shift*np.log1p(scaled) - (y + inverse_alpha)*adjustment
    offset = math.fsum(freq * math.fsum(math.log1p(ratio_shift * (alpha*j/(1 + alpha*j)))
                                        for j in range(int(count)))
                       for count, freq in frequencies)
    return math.fsum(terms) + offset


def dispersion_profile(fit_at, compare_close=None):
    """Bracket the best grid point, then retain one fitted point per search step."""
    lower, upper = -10.0, 7.0
    grid = np.linspace(lower, upper, DISPERSION_GRID_SIZE)
    points = {}

    def evaluate(point):
        if point not in points:
            try:
                fit = fit_at(point)
                points[point] = fit if math.isfinite(fit[2]) else None
            except (ArithmeticError, np.linalg.LinAlgError):
                points[point] = None
        return points[point]

    def value(point):
        fit = evaluate(point)
        return fit[2] if fit is not None else -math.inf

    def prefer(a, b):
        left, right = value(a), value(b)
        if compare_close is not None and math.isfinite(left) and math.isfinite(right) and a != b:
            if abs(left-right) <= likelihood_noise(left, right, 1):
                shift = compare_close(a, points[a], b, points[b])
                return shift < 0 or (shift == 0 and a < b)
        return left >= right

    index = max(range(len(grid)), key=lambda i: value(grid[i]))
    best = grid[index]
    fit = points[best]
    if fit is None:
        return None, None, "NB2 profile failed"
    if best in (lower, upper):
        return None, None, "NB2 optimum at search boundary"

    lo, hi = grid[index-1], grid[index+1]
    fraction = (math.sqrt(5) - 1)/2
    left, right = hi - fraction*(hi-lo), lo + fraction*(hi-lo)
    left_value, right_value = value(left), value(right)
    for iteration in range(26):
        # If both probes fail, keep the side with the best successful point.
        keep_left = prefer(left, right)
        if left_value == right_value == -math.inf:
            keep_left = best <= (left + right)/2
        if keep_left:
            hi, right, right_value = right, left, left_value
            if iteration < 25:
                left = hi - fraction*(hi-lo)
                left_value = value(left)
        else:
            lo, left, left_value = left, right, right_value
            if iteration < 25:
                right = lo + fraction*(hi-lo)
                right_value = value(right)
        if left != best and prefer(left, best):
            best, fit = left, points[left]
        if right != best and prefer(right, best):
            best, fit = right, points[right]
    return best, fit, None


def fit_nb_or_poisson(x, y):
    beta = np.zeros(x.shape[1])
    beta[0] = np.log(y.mean())
    try:
        if empty_binary_cell(x, y, logistic=False):
            raise ArithmeticError("count separation in binary covariate")
        poisson = fit_count(x, y, 0, beta)
    except (ArithmeticError, np.linalg.LinAlgError):
        return fit_poisson_firth(x, y), 0.0, "Bias-reduced Poisson HC1 (count separation)"
    frequencies = sorted(Counter(y).items())

    def at(log_alpha):
        return fit_count(x, y, math.exp(log_alpha), poisson[0])

    def compare_close(left, left_fit, right, right_fit):
        mu = np.exp(x @ left_fit[0])
        eta_shift = x @ (right_fit[0] - left_fit[0])
        return count_likelihood_shift(y, mu, math.exp(left), right-left, eta_shift, frequencies)

    try:
        best, fit, fallback = dispersion_profile(at, compare_close)
        if fallback is not None:
            return poisson, 0.0, f"Poisson HC1 ({fallback})"
        beta, cov, ll = fit
        if ll <= poisson[2] + 1e-6:
            return poisson, 0.0, "Poisson HC1 (NB2 dispersion at zero boundary)"
        # Include joint beta/dispersion curvature using the observed information.
        alpha = math.exp(best)
        eta = x @ beta
        mu = np.exp(eta)
        h = 1e-3

        def fixed_score(log_alpha):
            factor = 1 + math.exp(log_alpha)*mu
            return x.T @ ((y-mu)/factor)

        cross = (fixed_score(best-h) - fixed_score(best+h))/(2*h)
        left_shift, right_shift = (count_likelihood_shift(y, mu, alpha, shift, 0, frequencies)
                                   for shift in (-h, h))
        dispersion_info = -(left_shift + right_shift)/h**2
        if dispersion_info <= 0:
            return poisson, 0.0, "Poisson HC1 (NB2 dispersion information singular)"
        joint_beta_information = np.linalg.inv(cov) - np.outer(cross, cross)/dispersion_info
        if np.min(np.linalg.eigvalsh(joint_beta_information)) <= 0:
            return poisson, 0.0, "Poisson HC1 (NB2 joint information singular)"
        return (beta, np.linalg.inv(joint_beta_information), ll), alpha, "Negative binomial NB2, profiled dispersion"
    except (ArithmeticError, np.linalg.LinAlgError):
        return poisson, 0.0, "Poisson HC1 (NB2 profile failed)"


def shuffle_odds(exposure, outcome):
    rng = np.random.default_rng(SEED)
    permutations = rng.permuted(np.broadcast_to(exposure, (SHUFFLES, len(exposure))), axis=1)
    a = permutations[:, outcome].sum(axis=1)
    b = int(exposure.sum()) - a
    c = int(outcome.sum()) - a
    d = len(exposure) - a - b - c
    if not (exposure.any() and not exposure.all() and outcome.any() and not outcome.all()):
        return None
    counts = np.stack([a, b, c, d]).T
    lookup = {cells: odds(cells)[0] for cells in set(map(tuple, counts))}
    values = [lookup[t] for t in map(tuple, counts)]
    return np.quantile(values, [0.025, 0.5, 0.975]).tolist()

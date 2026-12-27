"""A real DPO run on four answers. The model is as small as it gets: one number (a logit) for each
of 4 possible answers to one question, with the shares the softmax of the logits gives. The
reference model is the starting model, frozen. The 3 preference pairs are made up, and so are the
reference shares. The loss is the one of the DPO paper (Rafailov et al., 2023),

    L = - mean over pairs of  ln σ( β [ ln(π(y⁺) / π_ref(y⁺)) - ln(π(y⁻) / π_ref(y⁻)) ] ),

and the update is plain gradient descent on the 4 logits with learning rate 1, with the gradient
worked out by hand: for a pair, d loss / d logit(y⁺) = - σ(-m) β (1 - π(y⁺)) ... the derivative of
the margin m through the softmax is β (e⁺ - e⁻) - β (π(y⁺) - π(y⁻)) 1, which sums to zero over the
logits, so the shares stay a probability distribution without further care (checked below against a
finite difference)."""

import math

from visuals import bars, step

ANSWERS = [
    "1 a cause, then one task",
    "2 many causes, no advice",
    "3 wilting is normal",
    "4 the plant is dying",
]
REFERENCE = [0.30, 0.40, 0.20, 0.10]
PAIRS = [(0, 1), (0, 2), (1, 3)]  # (preferred, rejected) by index
RATE = 1.0
assert abs(sum(REFERENCE) - 1) < 1e-12


def softmax(z):
    top = max(z)
    e = [math.exp(v - top) for v in z]
    s = sum(e)
    return [v / s for v in e]


def sigma(x):
    return 1 / (1 + math.exp(-x))


def margins(z, beta):
    pi = softmax(z)
    return [beta * (math.log(pi[w] / REFERENCE[w]) - math.log(pi[l] / REFERENCE[l])) for w, l in PAIRS]


def loss(z, beta):
    return sum(-math.log(sigma(m)) for m in margins(z, beta)) / len(PAIRS)


def gradient(z, beta):
    pi = softmax(z)
    g = [0.0] * len(z)
    for (w, l), m in zip(PAIRS, margins(z, beta)):
        coefficient = -sigma(-m) * beta / len(PAIRS)
        # m = beta (z_w - z_l) + terms that cancel in the softmax's log normaliser: ln π_w - ln π_l = z_w - z_l
        g[w] += coefficient
        g[l] -= coefficient
    return g


START = [math.log(p) for p in REFERENCE]
assert [round(v, 6) for v in softmax(START)] == REFERENCE
assert round(loss(START, 1.0), 3) == round(math.log(2), 3) == 0.693

# The analytic gradient against a finite difference.
for beta in (0.5, 1.0, 2.0):
    z0 = [0.3, -0.2, 0.1, 0.5]
    for i in range(4):
        up = z0[:]
        down = z0[:]
        up[i] += 1e-6
        down[i] -= 1e-6
        assert abs((loss(up, beta) - loss(down, beta)) / 2e-6 - gradient(z0, beta)[i]) < 1e-7


def train(beta, until=0.1, limit=100_000):
    z = START[:]
    n = 0
    while loss(z, beta) > until and n < limit:
        g = gradient(z, beta)
        z = [a - RATE * b for a, b in zip(z, g)]
        n += 1
    return z, n


def shares_after(beta, steps):
    z = START[:]
    for _ in range(steps):
        z = [a - RATE * b for a, b in zip(z, gradient(z, beta))]
    return softmax(z)


# What each beta does in the same run: the number of steps until the mean loss is under 0.1.
BETAS = [0.5, 1.0, 2.0]
runs = {beta: train(beta) for beta in BETAS}
stops = {beta: n for beta, (_, n) in runs.items()}
final = {beta: [round(p, 3) for p in softmax(z)] for beta, (z, _) in runs.items()}
assert stops == {0.5: 78, 1.0: 19, 2.0: 4}, stops
assert final[1.0] == [0.832, 0.140, 0.022, 0.005], final
assert final[0.5][0] > 0.97 and final[2.0][0] == 0.606, final

BETA = 1.0
STEPS = [0, 1, 3, 10, stops[BETA]]
snapshots = {t: shares_after(BETA, t) for t in STEPS}
losses = {t: loss([math.log(p) for p in snapshots[t]], BETA) for t in STEPS}
printed = {t: [round(p, 2) for p in snapshots[t]] for t in STEPS}


def picture(t):
    pi = snapshots[t]
    return bars(*[(ANSWERS[i], pi[i] * 100, percent(pi[i])) for i in range(4)])


# The worked pair 1 ≻ 2 at step 10.
pi10 = snapshots[10]
a = round(math.log(round(pi10[0], 2) / 0.30), 2)
b = round(math.log(round(pi10[1], 2) / 0.40), 2)
margin = round(BETA * (a - b), 2)  # from the printed numbers, so they add up
assert [a, b, margin] == [0.9, -0.64, 1.54], (a, b, margin)
assert round(sigma(margin), 2) == 0.82 and round(-math.log(sigma(margin)), 2) == 0.19
assert [round(v, 2) for v in printed[10][:2]] == [0.74, 0.21]

def percent(p):
    return f"{p * 100:.0f}%" if p >= 0.01 else f"{p * 100:.1f}%"


last = stops[BETA]
assert round(losses[last], 3) == 0.099 and losses[last] < 0.1
step("Step 0: the model is its reference: every margin is 0, σ(0) = 0.5, the loss is ln 2 = 0.69.", picture(0))
step(f"Step 1: each pair pulls its preferred answer up and its rejected one down; answer 1: 30% to {percent(snapshots[1][0])}.", picture(1))
step(f"Step 3: answer 1 at {percent(snapshots[3][0])}, answer 4 at {percent(snapshots[3][3])}; answer 2 is chosen over 4 and rejected by 1.", picture(3))
step(f"Step 10: answer 1 at {percent(snapshots[10][0])}. Pair 1 over 2: margin {margin:.2f}, σ = {sigma(margin):.2f}, loss {-math.log(sigma(margin)):.2f}.", picture(10))
step(f"Step {last}: mean loss {losses[last]:.3f}. Answer 1 is at {percent(snapshots[last][0])} and answer 4 at {percent(snapshots[last][3])}.", picture(last))

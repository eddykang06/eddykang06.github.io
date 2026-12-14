---
title: Notes on Flow Matching for Protein Backbones
date: 2026-12-10
image: images/placeholder.svg
---

*How to use this file: names that start with `_` are drafts and aren't published. Copy this file and rename it without the `_`. The file name becomes the URL, so `flow-matching.md` goes to `eddykang.com/blog/flow-matching`. Then change the title and date above (the date is always written as YYYY-MM-DD). The `image:` line is optional: save the picture next to the post in `content/blog/` and write just its file name (`image: flow-matching.png`), or point to one in the site's `images/` folder (`image: images/nrfm.webp`). It's shown beside the post in the blog list and when the link is shared. Leave the line out to use a plain gray placeholder. Everything below is a made-up sample post that shows what each kind of formatting looks like.*

This is a **synthetic sample post** to preview how blog posts render. None of it is real research.

## Why flow matching?

Diffusion models learn to reverse a noising process. Flow matching instead learns a *velocity field* that carries noise to data along simple paths. With the linear path $x_t = (1 - t)\,x_0 + t\,x_1$, the target velocity is just $u_t = x_1 - x_0$.

The training objective is a plain regression:

$$
\mathcal{L}(\theta) = \mathbb{E}_{t \sim \mathcal{U}[0,1],\; x_0, x_1}\left[\lVert v_\theta(x_t, t) - (x_1 - x_0) \rVert^2\right].
$$

At sampling time, integrate the ODE $\frac{dx_t}{dt} = v_\theta(x_t, t)$ from $t = 0$ to $t = 1$.

## What I tried

1. Train on backbone frames from a small structure set.
2. Compare Euler and midpoint integration.
3. Measure designability at 10, 50 and 100 steps.

Some quick observations:

- Fewer steps hurt less than expected.
- Midpoint integration was worth its extra cost below 20 steps.
- The model sometimes produced *knotted* loops, which is a known failure mode.

### Results

| Steps | Integrator | Designability |
|------:|:-----------|--------------:|
| 10    | Euler      | 0.41          |
| 10    | Midpoint   | 0.58          |
| 50    | Euler      | 0.66          |
| 100   | Euler      | 0.69          |

### Code

```python
def sample(model, x0, steps=50):
    dt = 1.0 / steps
    x = x0
    for i in range(steps):
        t = i * dt
        x = x + dt * model(x, t)
    return x
```

> Flow matching makes the training loss boring, which is exactly what you want.

Inline code like `torch.compile` and [links](https://example.com) work too.

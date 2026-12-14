---
title: How to make good latents for diffusion
date: 2026-12-10
---

*How to use this file: names that start with `_` are drafts and aren't published. Copy this file and rename it without the `_`. The file name becomes the URL, so `flow-matching.md` goes to `eddykang.com/blog/flow-matching`. Then change the title and date above (the date is always written as YYYY-MM-DD). Everything below is a made-up sample post that shows what each kind of formatting looks like.*

Modern, large-scale diffusion models are typically run in latent space. (For image diffusion) the setup is usually something like this.
1. Take a VAE pre-trained on a ton of images.
2. Token your image data with the frozen encoder.
3. Train a diffusion model on the raw encoder outputs.
4. Sample from the diffusion model, then pass these samples through the frozen decoder.
5. Voila! Image generation!

The motivation is simple: images are pretty big, and training diffusion models is pretty expensive. So, if we running diffusion on a latents saves cost and typically seems to do pretty well. But the problem here is that we've split the pipeline into two steps that don't communicate. In other words, why would latents trained purely for reconstruction be well-suited for diffusion? Further, why would samples that look good in latent space also look good when decoded?

## The reconstruction-generation tradeoff

So, assuming that we *do* want to run diffusion on latents (pixel-space alternatives have also shown success!) there's, competing two forces at play here. 

**Reconstruction.** Ideally we want our latents to contain meaningful "stuff" about the original images! That might be semantic information, or geometric structure, or some other amorphous quality. But in the end, the point is that we need to be able to map back from latents to images with as little information loss as possible. That's role of reconstruction here. 

**Generation.** 

So, the question now is: 

*How do we obtain latents that are both diffusable and meaningful?* 

My goal here is to explore and outline some of the strategies that allows us to address the reconstruction-generation tradeoff. 



General layout:
- Direct regularization
	- Standard VAEs already kind of do this
	- Scale equivariance
	- SIG-Reg style stuff?
- Unifying the training schemes
	- The paper where they like use the same network for both, viewing both as information recovery objectives (forgot the name)
	- Unified Latents 
- Aligning latents to pretrained feature?
	- REPA and variants
- Forays into other ideas?
	- Ideas from the JEPA literature
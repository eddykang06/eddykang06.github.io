---
title: How to make good latents for diffusion
date: 2026-12-10
---
Modern, large-scale diffusion models are typically run in latent space. The setup is usually something like this.

1. Take a VAE pre-trained on a ton of images.
2. Tokenize your image data with the frozen encoder.
3. Train a diffusion model on the raw encoder outputs.
4. Sample from the diffusion model, then pass these samples through the frozen decoder.
5. Voila! Image generation!

The motivation is simple: images are pretty big, and training diffusion models is pretty expensive. So, running diffusion on latents saves cost and typically seems to do pretty well. But the problem here is that we've split the pipeline into two steps that don't communicate. In other words, why would latents trained purely for reconstruction be well-suited for diffusion? Further, why would samples that look good in latent space also look good when decoded?

## The reconstruction-generation tradeoff

So, assuming that we *do* want to run diffusion on latents (pixel-space alternatives are also gaining traction) there's competing two forces at play here. 

### Reconstruction 
Ideally we want our latents to contain meaningful "stuff" about the original images! That might be semantic information, or geometric structure, or some other amorphous quality. But in the end, the point is that we need to be able to map back from latents to images with as little information loss as possible. The typical approach is to minimize some sort of loss that takes the form



That's the role of reconstruction here. 

### Generation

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

## Direct regularization

### Standard VAEs

Standard VAEs actually do regularize latents via the ELBO:

$$
\mathcal{L}(\theta) = \mathbb{E}|| \hat{x} - x||^2 + \text{KL}(\varphi||\mathcal{N}(0, I_d))
$$
### Targeting spectral structure



### Imposing a diffusion prior

Includes Unified Latents

## Training tokenizers and diffusers together

### Latent collapse

## Representation alignment

### REPA
## References

1. Heek, J., Hoogeboom, E., Mensink, T., & Salimans, T. (2026). Unified Latents (UL): How to train your latents. *arXiv preprint arXiv:2602.17270*. [arXiv](https://arxiv.org/abs/2602.17270)
2. Ho, J., Jain, A., & Abbeel, P. (2020). Denoising diffusion probabilistic models. *Advances in Neural Information Processing Systems (NeurIPS)*. [arXiv](https://arxiv.org/abs/2006.11239)
3. Skorokhodov, I., Girish, S., Hu, B., Menapace, W., Li, Y., Abdal, R., Tulyakov, S., & Siarohin, A. (2025). Improving the diffusability of autoencoders. *International Conference on Machine Learning (ICML)*. [arXiv](https://arxiv.org/abs/2502.14831)
4. Yu, S., Kwak, S., Jang, H., Jeong, J., Huang, J., Shin, J., & Xie, S. (2025). Representation alignment for generation: Training diffusion transformers is easier than you think. *International Conference on Learning Representations (ICLR)*. [arXiv](https://arxiv.org/abs/2410.06940)

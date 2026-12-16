# Bio
I'm a third-year student at Harvard studying Applied Mathematics, Statistics, and Computer Science. I'm interested in the foundations of *diffusion and flow-based generative models* and their applications across biology, language, and robotics.

I’m currently working on hierarchical diffusion models in the [AI for Science and Medicine Lab](https://zitniklab.hms.harvard.edu/) at Harvard Medical School. I previously worked on ML for drug response prediction at Boston Children's Hospital. 

Please reach out! I'm always open to discussion regarding my research interests.

# Links
- [email](mailto:eddykang06@gmail.com)
- [linkedin](https://www.linkedin.com/in/eddy-kang/)
- [github](https://github.com/eddykang06)
- [x](https://x.com/eddykang06)

<!-- Hidden for now: the research page is off until there's a publication or arXiv paper.
To bring it back, delete these comment marks and add `## Title` entries (with `- Authors:` lines) below.
The sentence under the heading is optional; it shows on the research page.
# Research
I’m interested in the foundations of diffusion and flow-based generative models and their applications to science, language, and robotics.
-->

<!-- Hidden for now: delete these comment marks to show Updates on the homepage again.
# Updates
- Sep 2026: Joined the [AI for Science and Medicine Lab](https://zitniklab.hms.harvard.edu/) at Harvard Medical School.
- Jun 2026: Started [PRISE](https://uraf.harvard.edu/prise) summer research fellowship at Harvard.
- Jan 2026: Joined the [van Opijnen Lab](https://www.vanopijnenlab.com/) at Boston Children's Hospital.
- Sep 2025: Joined the [Bhattacharyya Lab](https://www.bhattacharyyalab.org/) at the Broad Institute.
- Jun 2025: Started a research internship with the [Miller Lab](https://millerlab.omrf.org/) at the Oklahoma Medical Research Foundation.
-->

# Projects

Here are some of my technical projects, as well as some tools I've built optimize my daily workflows for efficiency!

## On-Policy Distillation for Robot-Use Agents
- Venue: Final Project for CS 2420: Computing at Scale, 2026
- Links: [project page](https://eddykang.com/robot-distillation/), [code](https://github.com/ericjkge/robot-distillation)
- TLDR: On-policy distillation for a recently developed [robot-use LLM](https://mit-han-lab.github.io/pear-blog/) from 27B to 9B to reduce reasoning latency.
- Abstract: Robot-use agents reason in text before taking each action, which can make them slow. We distill the 27B PEAR policy into a Qwen3.5-9B student through supervised fine-tuning (SFT) and on-policy distillation (OPD), in which the teacher scores every token of the student's own simulated rollouts. On 400 matched LIBERO episodes, OPD raises success from 53.50% to 58.75%. The students decode about 1.6× as fast as the teacher on H200s, but repeated reasoning makes their average episode slower. A 16,384-token cap per reasoning round raises the distilled student's success to 61.50% and cuts its mean time from 12.6 to 9.9 minutes per episode, below the teacher's 10.6.
- Image: images/robot-distillation.webp
- Hover: images/robot-distillation.mp4

## Noise-Robust Flow Maps
- Venue: Final Project for CS 2243: Algorithms for Data Science, 2026
- Links: [paper](images/noise-robust-flowmaps.pdf), [project page](https://eddykang.com/noise-robust-flowmaps/), [code](https://github.com/eddykang06/noise-robust-flowmaps)
- TLDR: A novel framework for few-step generation from corrupted training data.
- Abstract: Scientific data often consist of noisy measurements, while training a flow map assumes access to clean training data. We provide a simple, self-contained, distillation-free recipe for training flow maps from scratch on a mix of clean and noisy data. For Gaussian noise of known level, a noisy sample already lies on the interpolant path, and adding only the missing noise yields an unbiased estimate of the velocity. This estimate replaces the clean target in any flow map loss whose target is affine in the conditional velocity, including MeanFlow, self-distillation, and continuous-time consistency models. When the noise level is unknown, it can be estimated from the clean subset. On CIFAR-10 with 10% clean images and the rest noised at σ = 0.5, our method improves one-step FID from 8.46 (clean subset only) to 5.92, closing 63% of the gap to training on fully clean data. On fluorescence microscopy with real camera noise, it lowers the one-step Fréchet distance on features of a microscopy foundation model from 6.18 to 4.55.
- Image: images/nrfm.webp
- Hover: images/nrfm.mp4

## research-interns
- Links: [code](https://github.com/eddykang06/research-interns)
- Description: A tmux-based, multi-agent pipeline for running research directions on Slurm clusters.
- Image: images/research-interns.webp
- Hover: images/research-interns.mp4

## mini-gLM: A Minimal Genomic Language Model
- Links: [code](https://github.com/eddykang06/mini-gLM)
- Description: An encoder-only linear-attention language model pre-trained on the human genome.

## Forecasting Drug-Related Emergency Department Visits
- Links: [code](https://github.com/eddykang06/staix26_seasthemoment), [challenge](https://statsupai.org/STAIX2026/challenge.html)
- Description: A modular XGBoost predictor and feature engineering pipeline for forecasting emergency department visit rates from multimodal public health data.
- Image: images/staix-mat-density.webp
- Hover: images/staix-mat-density.mp4

<!-- Hidden for now: delete these comment marks to show Teaching on the research page again.
# Teaching
- Spring 2027 - [LS50b](https://ls50.hsites.harvard.edu/): Integrated Science
- Spring 2026 - [LS50b](https://ls50.hsites.harvard.edu/): Integrated Science
-->

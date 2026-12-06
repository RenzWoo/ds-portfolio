---
title: "Dropout or weight decay? What 2,000 Fashion-MNIST images taught me about overfitting"
description: A controlled comparison of dropout and weight decay (AdamW) on a small CNN trained with 2,000 Fashion-MNIST images, three seeds, with the generalisation gap and validation accuracy reported side by side.
---

## 1. Hook
Imagine preparing for an exam by memorising last year's paper word for word. You would ace that paper and struggle with the next one. A neural network does the same when it has more capacity than data: it memorises the training set instead of learning the pattern, which is called overfitting. I trained a small CNN on only 2,000 Fashion-MNIST images and asked which of two standard fixes, dropout or weight decay, helps more. 

## 2. Explanation

**Dropout.** During training, dropout randomly switches off a fraction of the units in a layer at every step. In my network it sits in the fully connected part, before the 128-unit layer and before the output layer. Which units are off changes with every batch, so the network cannot rely on any single unit and has to spread what it knows across many of them. At evaluation time dropout is off and all units are used. One warning: PyTorch's number is the probability of *dropping* a unit, while the original paper [1] uses p for the probability of *keeping* it.

**Weight decay.** Weight decay pulls the weights a little towards zero at every step, so the network prefers smaller weights and a simpler function. With AdamW the update is

$$w \leftarrow w - \text{lr}\cdot\Delta_{\text{Adam}} - \text{lr}\cdot\lambda\cdot w$$

where $\Delta_{\text{Adam}}$ is the usual Adam step and $\lambda$ is the weight decay value.

**Why AdamW and not Adam with an L2 penalty?** If you put an L2 penalty in the loss, it becomes part of the gradient, and Adam then rescales that gradient separately for each weight, so the decay is uneven across weights. AdamW [2, 3] takes the decay out of the gradient and applies it directly to the weights, so every weight is multiplied by $(1 - \text{lr}\cdot\lambda)$ at each step. That is also why lr scales the decay: the shrink per step is $\text{lr}\times\lambda$.

**Generalisation gap.** I define it as validation loss minus training loss at the final epoch. A big gap means the model knows the training images much better than new images, which is overfitting.

## 3. Experiment setup

| Item | Value |
|---|---|
| Dataset | Fashion-MNIST [6], 2,000 training images (a subset of the 54,000-image training split), 6,000 validation images (10% of 60,000), test set not used |
| Model | Small CNN: 2 conv blocks (32, 64 channels) with batch norm and ReLU, hidden layer 128, 421,834 trainable parameters |
| Optimizer | AdamW, lr = 1e-3 |
| Batch size / epochs | 64 / 15 (480 optimizer steps), no early stopping |
| Seeds | 0, 1, 2 (seed controls init, split and shuffling) |
| Varied | Dropout 0.25, 0.5, 0.75 (wd = 0); weight decay 0.01, 0.1, 1.0 (dropout = 0); baseline (both 0) |
| Code | [regularisation_experiment.ipynb](https://github.com/RenzWoo/Regularisation/blob/main/regularisation_experiment.ipynb) |

I changed one thing at a time, so any change in the gap can be traced to that one regulariser. Training metrics are measured in eval mode (dropout off) on the same 2,000 training images, so train and validation numbers come from the same network behaviour; otherwise dropout noise would inflate the training loss and make the gap look smaller than it is. The test set stays untouched, so it is still a fair final check, and all comparisons use the validation set.

## 4. Results

![Train and validation loss per epoch for all seven settings](../images/fig1_loss_curves.png)

**Figure 1.** Training (dashed) and validation (solid) loss per epoch, mean of 3 seeds. Without regularisation the training loss sinks to about 0.02 while the validation loss hovers between roughly 0.44 and 0.52 and never follows it down. Dropout pulls the two curves together, and at 0.75 they almost touch. Weight decay 0.01 and 0.1 look just like the baseline, and only 1.0 visibly lifts the training curve and lowers the validation curve.

![Final validation accuracy and generalisation gap](../images/fig2_accuracy_and_gap.png)

**Figure 2.** Final validation accuracy (left) and generalisation gap (right), mean ± std over 3 seeds. Every setting except dropout 0.75 lands between 85.6% and 86.5%, within about 0.6 points of the 86.23% baseline. Dropout 0.75 falls to 80.47%. The gap shrinks steadily as dropout grows (0.461 down to 0.065) but only moves for weight decay at 1.0 (0.338).

**Table 1.** Final-epoch results, mean ± std over 3 seeds. Gap = validation loss minus training loss.

| Setting | Val acc (%) | Val loss | Gap |
|---|---|---|---|
| Baseline | 86.23 ± 0.58 | 0.480 | 0.461 |
| Dropout 0.25 | 85.86 ± 0.89 | 0.439 | 0.359 |
| Dropout 0.5 | 85.59 ± 0.52 | 0.403 | 0.215 |
| Dropout 0.75 | 80.47 ± 0.12 | 0.500 | 0.065 |
| Weight decay 0.01 | 86.00 ± 0.44 | 0.486 | 0.459 |
| Weight decay 0.1 | 86.51 ± 0.39 | 0.468 | 0.446 |
| Weight decay 1.0 | 86.34 ± 0.60 | 0.404 | 0.338 |

## 5. Discussion

**The short version.** Dropout closed the train/validation gap more than weight decay did. But neither one raised validation accuracy by more than the seed-to-seed noise, and heavy dropout clearly hurt it.

**Without regularisation, the network memorises.** In the baseline panel of Figure 1 the network learns its 2,000 training images almost perfectly (train accuracy 99.93%, train loss about 0.02), yet validation loss sits at 0.480, a gap of 0.461. Dropout 0.5 cuts the gap to 0.215 and dropout 0.75 to 0.065. Weight decay 0.01 and 0.1 barely move it (0.459 and 0.446), while weight decay 1.0 brings it down to 0.338.

**A smaller gap is not a better model.** Dropout 0.75 has the smallest gap and the worst accuracy, about 5.8 points below baseline in every seed (-5.35, -6.57, -5.38). Its train accuracy is only 82.5%, so the gap is small because the model fits the training data badly, not because it generalises well. The best accuracy came from weight decay 0.1, which has almost the same gap as the baseline. Smallest gap and best accuracy are two different settings. The dropout paper calls 0.5 close to optimal for hidden units [1], but my 0.75 keeps only 25% of units, so underfitting is not surprising.

**Is any difference bigger than the noise?** Only dropout 0.75. The weight-decay differences from baseline are -0.23, +0.27 and +0.11 points, against a baseline seed std of 0.58.

- Weight decay 0.1 was ahead in two seeds and level in the third (+0.70, -0.03, +0.15). That is suggestive, but with 3 seeds it is not a finding.
- Dropout 0.5 was below baseline in all three seeds (-0.47, -0.72, -0.75), so a small real cost is plausible.
- Dropout 0.25 was also below baseline in all three seeds, but its mean (-0.38) is smaller than the seed std.

Using each run's best epoch instead of the last, every setting except dropout 0.75 lies between 86.0% and 86.8%.

**Which one closes the gap better?** At the strengths I tried, dropout 0.5 closes it more than weight decay 1.0 (0.215 vs 0.338), but in different ways. Dropout 0.5 ends with a train loss of roughly 0.19 against 0.02 for the baseline, so part of its smaller gap comes from fitting the training set less tightly. Weight decay 1.0 keeps train loss low (roughly 0.07); its gap shrinks because validation loss falls to 0.404, tied with dropout 0.5 (0.403) for the lowest of all seven. Neither turned that into higher accuracy.

**Theory vs. result.** I expected dropout to close the gap most and to give the best validation accuracy. Both regularisers reduced the gap, but a smaller gap did not give higher validation accuracy beyond noise. Possible reasons, none of which I tested:

1. *Weak weight decay does almost nothing here.* AdamW multiplies the weights by $(1 - \text{lr}\times\text{wd})$ each step [2, 3], so over 480 steps the maximum shrinkage is 0.5% for wd 0.01, 4.7% for wd 0.1 and 38.1% for wd 1.0. The best decay value also depends on the number of updates [2], so my conclusions apply to short training only.
2. *Batch norm.* Weights feeding a batch-norm layer are scale-invariant, so decay may mainly change the effective learning rate rather than model capacity [4]. That analysis is for L2, not AdamW, and my Linear layers have no batch norm after them.
3. *Loss vs. accuracy.* Regularisation can improve confidence (loss) without changing which class wins (accuracy). Weight decay and batch norm are known to influence calibration [5], but I did not measure calibration directly.

**Limitations.** Only three seeds, so the stds are themselves unreliable, and the seed also changes the data split. One architecture, one subset size, fixed lr and batch size, batch norm on, and final-epoch reporting. I compared settings and report accuracy on the same validation set (the test set was never used), so absolute numbers are slightly optimistic. Rerunning gave slightly different numbers (baseline 86.05% vs 86.23%), so exact figures are approximate.

## 6. Takeaways and references

1. Dropout 0.5 cut the gap from 0.461 to 0.215 and validation loss from 0.480 to 0.403, but accuracy did not rise (86.23% to 85.59%).
2. A small gap is not a good model on its own: dropout 0.75 has the smallest gap (0.065) and the lowest accuracy (80.47%).
3. With AdamW, lr = 1e-3 and 480 steps, weight decay only mattered at 1.0 (gap 0.338); 0.01 and 0.1 stayed at 0.459 and 0.446, like the baseline.

**References**
1. Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I., Salakhutdinov, R. (2014). *Dropout: A Simple Way to Prevent Neural Networks from Overfitting.* JMLR 15(56):1929-1958. https://jmlr.org/papers/v15/srivastava14a.html
2. Loshchilov, I., Hutter, F. (2019). *Decoupled Weight Decay Regularization.* ICLR 2019. https://arxiv.org/abs/1711.05101
3. PyTorch documentation, `torch.optim.AdamW`. https://docs.pytorch.org/docs/main/generated/torch.optim.AdamW.html (accessed December 2026)
4. van Laarhoven, T. (2017). *L2 Regularization versus Batch and Weight Normalization.* https://arxiv.org/abs/1706.05350
5. Guo, C., Pleiss, G., Sun, Y., Weinberger, K. Q. (2017). *On Calibration of Modern Neural Networks.* ICML 2017, PMLR 70:1321-1330. https://proceedings.mlr.press/v70/guo17a.html
6. Xiao, H., Rasul, K., Vollgraf, R. (2017). *Fashion-MNIST.* https://arxiv.org/abs/1708.07747
7. Ioffe, S., Szegedy, C. (2015). *Batch Normalization.* https://arxiv.org/abs/1502.03167
8. Class notebook `hyperparameters_lightning.ipynb` (model and data split adapted from it).

---
*AI-use note: Claude was used to assist with coding and improving explanation. The experiment run and the figures are from my own notebook.*

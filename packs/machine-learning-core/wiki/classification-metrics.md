+++
title = "Precision, recall and thresholds"
topics = ["Foundations"]
order = 7
+++

![Ten days of listings, 1 in 200 a scam: a check that approves everything is right 99.5% of the time and finds no scam, and the real check is right 99.1%](visuals/metrics-never.json)

A **classifier** answers yes or no. [Cranklet](wiki:ml-foundations#the-marketplace-in-these-lessons)'s scam check scores each listing from 0 to 1, and one at or above a threshold goes to a person. Its **accuracy**, the share right, hides what matters when scams are rare.

- **Ten days of listings**: 200,000, of which 1,000 are scams, 1 in 200.
- **A check that approves everything**: right on 199,000 listings, 99.5%, and it finds no scam.
- **The real check**, sending a score of 0.5 or more to a person: right on 198,233, 99.1%, and it finds 808 of the 1,000 scams.
- **Accuracy ranks the check that finds nothing first.** The pictures that follow use these same scores.

> **More detail.**
>
> - The scores are made up for the pictures: scams score high, harmless listings low, with some overlap. A real check's scores come from its model.
> - The class you look for, here a scam, is called the **positive** one. It is not a judgement that it is good.
> - With rarer scams, training itself needs care: weights or sampling change the scores, a threshold does not. See [one in a thousand](wiki:training-data-and-labels#one-in-a-thousand).

## The confusion matrix

![The 200,000 listings counted into four boxes: 808 scams sent to a person, 192 approved, 1,575 harmless listings sent, 197,425 approved](visuals/metrics-matrix.json)

To see what the check does, count the listings by what they are and what the check said. The four boxes are the **confusion matrix**.

- **True positive, TP**: a scam sent to a person. 808.
- **False negative, FN**: a scam approved. 192.
- **False positive, FP**: a harmless listing sent to a person. 1,575.
- **True negative, TN**: a harmless listing approved. 197,425.

> **More detail.**
>
> - The first word says whether the check was right, the second what it said.
> - The four add up to 200,000. The scams are TP + FN = 1,000, and the harmless listings FP + TN = 199,000.
> - Libraries lay the matrix out in different ways: look at which side holds the real classes.

## Precision and recall

![The four counts; precision asks about the listings sent to a person, recall about the scams](visuals/metrics-ask.json)

Each of the two measures is one question about the matrix. Precision asks about the listings the check sent, and recall about the scams there are.

$$
\text{precision} = \frac{TP}{TP + FP}
$$

Here TP is the scams sent to a person and FP the harmless listings sent, so TP + FP is everything sent: 808 of 2,383, 33.9%.

$$
\text{recall} = \frac{TP}{TP + FN}
$$

Here FN is the scams approved, so TP + FN is all the scams: 808 of 1,000, 80.8%.

- **Precision**: of what the check sent, how much was worth sending.
- **Recall**: of the scams there were, how many the check found.
- **Neither uses TN**, the 197,425 harmless listings approved.

> **More detail.**
>
> - **F1** is one number for both: 2 × precision × recall / (precision + recall), here 0.48. It is low when either is low.
> - Both are scores of one check at one threshold, measured on these ten days of listings, not on the ones the check was built from.

## Moving the threshold

![Precision and recall as the threshold goes from 0.1 to 0.9: at 0.3, 5.5% and 96.8%; at 0.5, 33.9% and 80.8%; at 0.7, 91.2% and 45.8%](visuals/metrics-threshold.json)

The threshold is a choice, not part of the model. Lower, and more listings go to a person, so more scams are found and more harmless ones are sent too.

- **0.3**: 17,532 listings sent in ten days, 96.8% of the scams found, 5.5% of those sent are scams.
- **0.5**: 2,383 sent, 80.8% found, 33.9% scams.
- **0.7**: 502 sent, 45.8% found, 91.2% scams.
- **Here, at every step**, a higher threshold gives a higher or equal precision and a lower recall.

> **More detail.**
>
> - Precision doesn't have to rise at every step of the threshold in other data. Recall never rises as the threshold does, since fewer listings are sent.
> - A person can look at only so many listings: how many a day is a limit on the threshold too. 2,383 in ten days is about 238 a day.

## ROC and precision-recall curves

![The ROC curve and the precision-recall curve of the same scam check, with rings at the thresholds 0.3, 0.5 and 0.7](visuals/metrics-curves.json)

Each curve joins one point for every threshold. The **ROC curve** has the false positive rate (FP / (FP + TN)) across and recall up. The **precision-recall curve** has recall across and precision up. The **AUC** is the area under the ROC curve.

- **AUC** is the chance that a random scam gets a higher score than a random harmless listing, a tie counting half. Here 0.989, over 1,000 × 199,000 pairs.
- **At 0.5**: a false positive rate of 0.8%, so the point sits near the corner, and a precision of 33.9%.

> **More detail.**
>
> - The dashed line of the ROC curve is a check that scores at random: an AUC of 0.5. The dashed line of the other curve is the share of scams, 1 in 200: the precision of sending everything.
> - A curve and a number say little by themselves: look at the threshold you will use.

## What many harmless listings flatter

![A table of six measures at the threshold 0.5, for ten days and for ten times as many harmless listings with the same scores](visuals/metrics-flatter.json)

Add harmless listings with the same scores as the ones already there: 1,990,000 instead of 199,000, and the same 1,000 scams. Some measures don't notice.

- **Flattered**: accuracy (99.1% to 99.2%), the false positive rate (0.8% both) and so the ROC curve and the AUC (0.989 both). They count the harmless listings that were left alone, and ten times as many of those looks as good, or better.
- **Not flattered**: precision falls to 4.9%, and the average precision (AP) to 0.499. They count the harmless listings that were sent, and there are ten times as many.
- **Recall** is 80.8% both times. It looks at the scams only, so the harmless listings don't change it.

> **More detail.**
>
> - The AP sums the precision at each threshold weighted by the recall it adds. scikit-learn's `average_precision_score` is this sum.
> - Accuracy tells it plainly: a check that approves every listing goes from 99.5% to 99.95% and finds no scam.

## Choosing the threshold from the costs

![The cost of ten days as the threshold goes from 0.02 to 0.98, with a lowest point at 0.42, and where it moves if a missed scam costs €500](visuals/metrics-cost.json)

Put a price on each mistake, and the lowest total cost gives the threshold. The prices are assumptions here: €100 for a scam that gets through, €2 for a listing that a person has to look at.

- **At 0.5**: 192 scams get through and 1,575 harmless listings are looked at: €22.4k in ten days.
- **At 0.42**: the lowest, €18.5k. Sending nothing to a person costs €100k, and sending everything €398k.
- **A listing is worth sending** when its chance of being a scam is above 2 / (2 + 100), 2 in 100. Listings scored 0.4 to 0.5 are scams 2.6 times in 100, those scored 0.3 to 0.4 only 0.5 times.
- **At €500 for a missed scam**, the lowest point moves down to 0.3: €49.1k, against €56.9k at 0.42.

> **More detail.**
>
> - The costs are guesses: a refund, a lost buyer, a minute of a person's time. Ask the people who pay them. The point is that the threshold follows from them, not from 0.5.
> - The 2 in 100 rule assumes the score is a chance. The scores here are not, as the next section shows, so the best threshold was found by trying them.

## Calibration

![Ten bins of score and the share of each that were scams: 2.6 in 100 for 0.4 to 0.5 and 99 in 100 for 0.8 to 0.9, and the scores replaced by those shares](visuals/metrics-calibration.json)

A score is **calibrated** when, of the listings scored 0.8, about 80 in 100 are scams. This check's scores are not: they rank the listings well, but they are not chances.

- **Scored 0.4 to 0.5**: 4,197 listings, 109 of them scams: 2.6 in 100, not 45.
- **Scored 0.8 to 0.9**: 171 listings, 170 scams: 99 in 100, not 85.
- **Calibrating** replaces each score by the share of its bin that were scams, learned on listings kept for it. 0.4 to 0.5 now reads 0.026.
- **The ranking and the threshold don't need it**, but a price, a promise or the rule of the section above does.

> **More detail.**
>
> - A model trained with the scams counted more, or with fewer harmless examples, gives chances that are too high by a known amount. A threshold changes the decision without touching them.
> - A model trained to give chances, such as [logistic regression](wiki:logistic-regression), may be closer to calibrated than one trained only to rank, but check it in the same way.
> - In scikit-learn, `calibration_curve` gives the bins of this picture. A calibration step is fitted on data the model was not trained on.

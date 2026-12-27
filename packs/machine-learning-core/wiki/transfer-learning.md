+++
title = "Transfer learning and little data"
topics = ["Deep learning"]
order = 6
+++

![A network trained on about a million photos loses its head, and gets a new one for 3 grades with 6,147 numbers to train on 300 photos](visuals/transfer-swap.json)

**Transfer learning** starts from a network trained elsewhere, on a large set, and adapts it to a small one. [Pomwick](wiki:deep-learning#the-company-in-these-lessons)'s new variety comes with 300 labelled photos: too few to train a [convolutional network](wiki:convolutional-networks) from nothing, but enough to teach a new last layer.

- **A body and a head**: the body turns a photo into features, 2,048 numbers; the head picks one of 1,000 kinds of things.
- **The sizes** are a ResNet-50's: a body of 23,508,032 numbers and a head of 2,048 × 1,000 + 1,000 = 2,049,000.
- **A new head** for Pomwick's 3 grades has 2,048 × 3 + 3 = 6,147 numbers, 0.03% of the network.
- **Training it** changes only those 6,147, and the body's features are used as they are.

> **More detail.**
>
> - Whether features learned on other photos help with apples is for validation photos to say: the picture cannot show it.
> - A body trained on Pomwick's own 60,000 photos of older varieties can be the start too. Photos are often scaled up to the size the body was trained on.

## Freeze, train the head, thaw

![The body is pretrained and the head random; stage 1 trains only the head with a rate of 0.01; stage 2 thaws the body with a rate of 0.001](visuals/transfer-stages.json)

A new head starts at random, so its first gradients are large and say little. Trained together with the body, they would flow back and damage its features. So train the head first with the body **frozen**, then **thaw** the body to train all of it, with a smaller rate.

- **Head first**: once the head gives sensible answers, its gradients are small, and the body can adapt without being wrecked.
- **Two rates**: the picture uses 0.01 for the head and 0.001 for the body (assumed). The body's weights are already good, so they move in smaller steps.
- **Batch normalisation** stores a mean and a variance that move in training mode even when its weights are frozen: keep those layers in inference mode, as `eval()` does in PyTorch.
- **Thawing is optional**: with 300 photos it can help a little or overfit quickly, and validation photos tell which.

> **More detail.**
>
> - A layer keeps its mean as new = 0.9 × old + 0.1 × the batch's. If the old photos' mean is 0.40 and the new variety's 0.55 (assumed), ten batches in training mode bring it to 0.50: 65% of the way. The weights after it were found for 0.40.
> - Often only the last blocks of the body are thawed, and the earlier ones stay frozen.

## From scratch or pretrained

![Assumed numbers: from scratch the training error falls to 0 and the validation error stays high; from pretrained weights both fall, validation to 13%](visuals/transfer-curves.json)

A body trained from scratch on 200 photos has millions of numbers to find and few photos to find them with. It fits those photos and does worse on others. A pretrained body starts with features that already work on photos.

- **Assumed numbers**: the curves are drawn from formulas to show the usual shapes. They are not a measurement, and real runs differ.
- **From scratch**: the error on training photos reaches 0 while the validation error stays near 36% to 40%.
- **Pretrained**: training error 6% and validation error 13% at the end: a smaller gap and a lower error.
- **Validation photos** are 50 of the 300, kept out of fitting. If you stop or choose by them, the final number needs 50 more that did neither.

> **More detail.**
>
> - 200 training, 50 validation and 50 test photos are an assumption for this lesson.
> - A pretrained start is not always better. When the new photos are very unlike the old and there are many, from scratch can catch up, so compare on validation photos.

## Augmentation

![A patch of an apple photo with 24 of 36 pixels red; mirrored, it has 24 and stays export; with its colours turned, 12 and the label no longer fits](visuals/transfer-augment.json)

**Augmentation** shows the network a changed copy of each training photo, a different one each epoch, so 200 photos look like many more. A change must keep the label true.

- **Keeps it**: a mirror image. The camera looks down on the apple, so a mirrored apple has the same red share, 24 of 36 pixels, and grade.
- **Breaks it**: turning the colours. It has 12 red pixels, 0.33, a shop apple, but the label says export.
- **Also breaks it**: a crop that cuts out the only bruise leaves a clean apple labelled bruised.
- **Training photos only**: validation and test photos are left as the camera took them.

> **More detail.**
>
> - The rule that export needs a red share of 0.6 is an assumption, and the patch counts pixels as red or not.
> - Small shifts, small turns and mild changes of brightness keep the grade of most apples, but a change that alters what the grade depends on does not.

## How much to train

![Two small tables: with 300 photos like the old ones, train the head only; with 60,000, the head then the body; for unlike photos, an earlier layer's features, or all layers](visuals/transfer-choose.json)

How much of the network to train depends on how many labelled photos there are and how much they look like the photos it was trained on. These are rules of thumb: try them on validation photos.

- **Few photos, alike**: train the head only, then maybe thaw the last blocks.
- **Many photos, alike**: train the head, then thaw the body with a small rate.
- **Few photos, unlike** (thermal photos of apples): a classifier on the features of an earlier layer, which are less tied to the old photos.
- **Many photos, unlike**: train all layers, starting from the pretrained weights.

> **More detail.**
>
> - Pomwick's new variety is alike: the same camera and line, other apples. A thermal camera would give unlike photos.
> - With many unlike photos, comparing against a body trained from scratch is worth a run.

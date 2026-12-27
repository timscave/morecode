+++
title = "Pretraining and scaling"
topics = ["Language models"]
order = 6
+++

![A sentence of 7 tokens makes 6 questions with answers; the share the model gave to each true next token costs a loss, whose mean is 1.00 and whose perplexity is 2.7](visuals/pretrain-next.json)

**Pretraining** teaches a model to predict the next token of a vast amount of text, which is its own label. [Leafline](wiki:language-models#the-gardening-app-in-these-lessons)'s model would read 25.47 billion tokens, each the answer to one question.

The model gives every token of its vocabulary a share for coming next. The **loss** at a place is minus the logarithm of the share it gave to the token that came. A text's loss is the mean over its places, and its **perplexity** is e to that mean.

$$
\text{loss} = -\ln p, \qquad \text{perplexity} = e^{\text{mean loss}}
$$

Here p is the share the model gave to the token that really came next, ln the natural logarithm, and the mean is over the places of a text.

- **All made up**: the shares in this picture, and every model answer in these two lessons, are made up so that the sums can be done by hand.
- **The loss**: a share of 0.30 costs 1.20 and a share of 0.10 costs 2.30. Only the share of the token that came counts.
- **Perplexity**: the 6 losses have a mean of 1.00, and e^1.00 is 2.7, as unsure as a pick among 2 to 3 equally likely tokens.
- **The two ends**: a model always sure and right has perplexity 1. One that knew nothing has 32,000, one for each token.

> **More detail.**
>
> - One pass gives every share at once, as the [causal mask](wiki:attention#the-mask) keeps each place from seeing the token it predicts.
> - Perplexity is read on text kept out of training, as in [data splits](wiki:data-splits-and-leakage). It is per token, so models with different tokenizers have perplexities that cannot be compared.

## Raw pages to training text

![Eight made-up web pages: spam, a page too short, a copy, a near copy and a test question are dropped, 3 are kept; and how often GPT-3's training saw each source, from 0.44 times to 3.4 times](visuals/pretrain-data.json)

Web pages are not training text yet. A pipeline **filters** out what teaches little, removes **copies**, and sets how often each source is read, its **mix**.

- **Filter**: by rules, or by a classifier. GPT-3's was a logistic regression trained to tell WebText (pages Reddit users had linked), Wikipedia and books from raw Common Crawl; 570 GB were kept of 45 TB of compressed text.
- **Copies**: exact copies, and near copies with a few words changed, are found by hashing. One paper found a sentence of 61 words more than 60,000 times in a web set.
- **Mix**: sources are not read in proportion to their size. GPT-3 saw Wikipedia 3.4 times, and the filtered Common Crawl, its largest source, 0.44 times.
- **Test text**: a test question that is also in the training text gives a score that says little, as the model may have read its answer. GPT-3's makers tried to remove such overlaps, and a bug in their filter left some. See [data splits and leakage](wiki:data-splits-and-leakage).

> **More detail.**
>
> - "Deduplicating Training Data Makes Language Models Better" (2021) found that models trained on the deduplicated text repeat memorised text 10 times less often, and that over 4% of the validation sets it studied overlapped with their training sets.
> - GPT-3's near-copy removal cut its sets by 10% on average. The mix is Table 2.2 of "Language Models are Few-Shot Learners" (2020).
> - Leafline's 600 answers are 120,000 tokens, 0.0005% of what its run would read. Its test questions must be kept out of every text it trains on.

## More compute, lower loss

![The loss fitted by the first scaling paper falls by about 11% for each tenfold of compute: 2.98 at 0.1 PF-day and 2.66 at 1](visuals/pretrain-compute.json)

"Scaling Laws for Neural Language Models" (2020) trained decoder transformers of 768 to 1.5 billion non-embedding parameters on up to 23 billion tokens of web text (WebText2), and read their loss on text kept apart. It fitted formulas to what it saw.

- **Found**: with the best size and enough data, loss L falls as a power of compute, L = (3.1 × 10⁸ ÷ C)^0.050 with C in PF-days, 8.64 × 10¹⁹ operations each (equation 1.3 and Table 5).
- **Slow**: each tenfold of compute multiplies the loss by 10^−0.05 = 0.891, about 11% lower, and the curve did not bend over the 8 orders of magnitude of compute the paper measured.
- **Not Leafline's numbers**: the constant 3.1 × 10⁸ belongs to that paper's text and tokenizer, and its runs end near 1 PF-day. The shape is the lesson, not the value.

> **More detail.**
>
> - The same paper found that depth and width mattered little in a wide range, and that larger models need fewer tokens to reach the same loss.
> - It also fitted the loss for size alone, (8.8 × 10¹³ ÷ N)^0.076, and for data alone, (5.4 × 10¹³ ÷ D)^0.095, with N the non-embedding parameters and D the tokens.

## Sharing compute between size and data

![For Leafline's budget the formula's loss is lowest near 29 tokens per parameter and only 0.001 higher at 20; with ten times the compute, one paper grows the model 5.4 times and the tokens 1.9, the other 3.2 times each](visuals/pretrain-share.json)

For a fixed budget, a bigger model reads fewer tokens, and a smaller one more. The loss is lowest in between, and two papers say where.

$$
C \approx 6 \, N \, D
$$

Here C is the operations of a training run, N the parameters and D the tokens it reads: about 2 operations for each parameter and token going forward, and 4 going back.

- **They disagree**: with ten times the compute, the 2020 paper grows the model 5.4 times and the tokens 1.9 times; "Training Compute-Optimal Large Language Models" (2022), by its first method, grows both 3.2 times. Two 2024 papers trace much of the gap to how the 2020 runs were counted and tuned.
- **The second measured** over 400 models of 70 million to over 16 billion parameters on 5 to 500 billion tokens, by 3 methods. Its Chinchilla, with 70 billion parameters on 1.4 trillion tokens, beat Gopher, with 280 billion on 300 billion, for the same compute.
- **About 20 tokens a parameter** is that paper's result for its models and text: 1 billion parameters on 20.2 billion tokens, by its first method. Its formula, third method, puts the lowest loss for Leafline's budget near 29, and the bowl is flat: 0.001 higher at 20.
- **More in practice**: a model is used many times, so a smaller one trained on more tokens costs less at each answer. A paper that counted that found that a team expecting about 1 billion requests should train smaller models for longer.
- **6 N D counts** the matrix products with the parameters. It leaves out attention's scores, which grow with the context, the norms, and repeating work to save memory.

> **More detail.**
>
> - At 10²¹ operations the 2022 paper reads 4.68 billion parameters from the 2020 fit and 2.86 billion from its own first method. It trained 4.74 and 2.80 billion, and the smaller reached the lower training loss.
> - The 2024 papers name causes: counting non-embedding rather than all parameters, at small sizes (Pearce and Song), and the cost of the last layer, warm-up and optimizer tuning (Porian and others), which gave excellent agreement with the 2022 paper once corrected.
> - The curve is the 2022 paper's formula (Appendix D.2), 1.693 + 406.4 ÷ N^0.339 + 410.7 ÷ D^0.285, with the unrounded constants of Table 3 of a 2024 replication. The rounded ones printed in the paper (1.69, 0.34, 0.28) put the lowest point at 43 a parameter, and the replication found that rounding biases predictions.

## What Leafline's run would need

![Leafline's model would read 25.47 billion tokens, need 1.946 × 10²⁰ operations and 56.3 GPU-days at 40 trillion a second; shared by 8 GPUs, 7.0 days, by 64, 0.88](visuals/pretrain-run.json)

Take Leafline's model of [1,273,595,904 parameters](wiki:transformer-block#counting-parameters). Two things are assumed: 20 tokens for each parameter, and the GPU of [Making LLMs fast](wiki:llm-inference), 100 trillion operations a second at its peak, 40% in use.

- **Tokens**: 20 × 1,273,595,904 = 25.47 billion, about 19 billion words. Leafline's 600 answers are 120,000 tokens.
- **Operations**: 6 × 1,273,595,904 × 25.47 billion = 1.946 × 10²⁰.
- **Time**: 100 × 10¹² × 0.4 = 4 × 10¹³ a second, so 1.946 × 10²⁰ ÷ 4 × 10¹³ = 4.866 million seconds, 56.3 GPU-days.
- **Shared**: 7.0 days on 8 GPUs, 0.88 on 64, if every GPU stays at 40% and none waits for another.
- **So**: 7 days on 8 GPUs is within reach, but it needs 25 billion tokens of clean text and a team that handles failed runs. Most teams start from a model someone else pretrained, and tune it, as in [Fine-tuning and alignment](wiki:fine-tuning).

> **More detail.**
>
> - The 40% is an assumption. The PaLM paper (2022) reports 46.2% of the peak, which it calls model FLOPs utilization, for its 540-billion-parameter model on 6,144 TPU chips.
> - Real runs lose time to failures and restarts, to data loading and to the waits of the next sections.

## The memory of training

![Each parameter needs 16 bytes in training: 2 for the weight, 2 for its gradient, 4 for a 32-bit copy of the weight and 4 each for Adam's two averages; for Leafline that is 20.38 GB, and activations add 6.74 GB for one sequence of 4,096 tokens and 53.9 GB for 8](visuals/pretrain-memory.json)

Training keeps much more than the weights.

- **Weights and gradients**: 2 bytes each at 16 bits, 2.55 GB each.
- **The optimizer**: [Adam](wiki:optimizers#adam-a-step-for-each-weight) keeps two averages for every weight, and training at 16 bits keeps a 32-bit copy of the weights as well: 4 bytes each. In all 2 + 2 + 4 + 4 + 4 = 16 bytes a parameter, 20.38 GB.
- **Activations**: what the backward pass needs of the forward one. They grow with the batch: 6.74 GB for 1 sequence of 4,096 tokens and 53.9 GB for 8, by the count in More detail, on an assumed GPU of 80 GB.
- **Doing it twice**: keep only each layer's input and work the layer's forward pass again while going back: 7.73 GB for the 8, at a cost of 8 N D operations instead of 6 N D, a third more.

> **More detail.**
>
> - The 16 bytes are the count of the ZeRO paper (2019) for Adam with 16-bit training. Other setups keep other copies.
> - The activation count is an assumption: 16 vectors of 2,048 numbers a token in each layer at 16 bits, with attention's scores not kept, as a fused kernel works them out again.
> - "Training Deep Nets with Sublinear Memory Cost" (2016) trades memory for one more forward pass in this way.

## Several GPUs

![One step on 4 GPUs: split the data, each copy sends 3.82 GB; split the layers, a hand-over of 16.8 MB and 3 slots in 7 waiting; split the matrices, 96 sums of 67.1 MB and 9.66 GB sent by each](visuals/pretrain-gpus.json)

At 56.3 GPU-days, Leafline's run needs many GPUs working on one model. A step of 4 sequences of 4,096 tokens can be split three ways, and each copies, sends and waits differently.

- **The data**: each GPU holds the whole model, 20.38 GB of state, and works on 1 sequence. They add up the 2.55 GB of gradients, and each sends 3.82 GB, whatever the batch. All wait for the slowest.
- **The layers**: each holds 6 of the 24, 4.83 GB of state, and the first and last the table too, 5.88. A sequence passes on: 16.8 MB at each hand-over, and as much back. GPU 2 waits for GPU 1: with 4 sequences each waits 3 slots in 7.
- **The matrices**: each holds a quarter of every matrix, 5.10 GB, and all 4 sequences go through all. 96 times a step the results are added up, 67.1 MB each time: each GPU sends 9.66 GB, and each layer waits for its sum.
- **Which one**: Leafline's state fits one GPU, so the first. A model of 70 billion parameters needs 16 bytes each, 1.12 TB, which no GPU holds: split it by layers or matrices, or share its state out as in ZeRO below. Matrices send the most, so they stay inside one machine.

> **More detail.**
>
> - ZeRO (2019) splits the weights, gradients and optimizer states over the n GPUs of the first way, to 16 ÷ n bytes a parameter at its third stage, for 1.5 times the sending. For 7.5 billion parameters on 64 GPUs it counts 120 GB down to 1.9 GB each.
> - Sends are counted for a ring that adds up over n GPUs, 2 × (n − 1) ÷ n of the size, and leave out the norms and the table's scores. The matrix split needs 2 sums forward and 2 back in each layer ("Megatron-LM", 2019); the layer split only hands vectors on.
> - A pipeline's wait is (n − 1) ÷ (M + n − 1) for n GPUs and M micro-batches, in the schedule of the GPipe paper (2018).

## A base model completes

![After the question alone, a base model's next text is an answer in 18% of the made-up shares; after a question-and-answer layout, 90%, but 55% go on with another question](visuals/pretrain-base.json)

The result of pretraining is a **base model**. It continues text, and a question is text. What follows a question on the web may be more questions, a list of topics or an answer, and nothing makes it stop after the answer.

- **Alone**: after “Why are my courgettes wilting?”, an answer is 18% of what comes next here. Most are other questions or a list.
- **A layout** of “Question: … Answer:” makes an answer likelier, 90%, but it goes on with another question in 55%.
- **What it has**: a great deal learned from text, and a feel for many styles of it.
- **What it lacks**: doing as asked, in the voice Leafline wants, and stopping after the answer. [Fine-tuning and alignment](wiki:fine-tuning) teaches those.

> **More detail.**
>
> - The shares are made up, to show what to expect, not measured on a model.
> - A base model writes with the loop of [Generating text](wiki:generating-text). Chat models are trained from a base model with answers written in a fixed layout of roles and an end-of-answer token.

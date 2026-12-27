+++
title = "Fine-tuning and alignment"
topics = ["Language models"]
order = 7
+++

![A base model given a question writes more questions; tuned on instructions it answers in a general way; tuned on preferences it gives the likely cause first and one thing to do today](visuals/tune-stages.json)

A base model continues text. To make it answer as a product needs, it is trained further, in stages, on far fewer examples.

**Instruction tuning** shows it questions with written answers, then **preference tuning** shows it which of two answers people picked. As in [transfer learning](wiki:transfer-learning), it starts from what was pretrained and changes little.

- **Made up**: the answers in this picture are made up for the lesson, as is every model answer in these two lessons. No model wrote them.
- **Same start**: each stage begins from the pretrained weights and runs for far fewer steps than [pretraining](wiki:pretraining-and-scaling). Instruction tuning is next-token training on the answers; the later stages use other losses, below.
- **Alignment** is the name for making a model's answers match what people want of it: useful, honest and not harmful. Its methods are in this lesson, and none of them settles it.

> **More detail.**
>
> - A chat model is the result of several stages whose order and number differ from one team to another. This lesson takes them one at a time.

## What the training data looks like

![Four kinds of example: a text, a question with an answer, a question with two answers one preferred, a question with a check; Leafline has 25.47 billion tokens, 600 answers, and assumes 2,000 pairs and 600 questions with checks](visuals/tune-data.json)

What an example holds changes at each stage, and so does how many are needed.

- **Instruction**: a question and the answer someone wrote. Leafline's 600 gardeners' answers are of this kind.
- **Preference**: a question, two answers and the one people picked. Leafline would need to collect them: 2,000 pairs is an assumption.
- **Checkable**: a question and a program that says whether an answer is right, as for a sum or an answer in a set format.
- **Few, not many**: pretraining reads 25.47 billion tokens; the 600 answers are 120,000. A paper that tuned a 65-billion-parameter model on 1,000 chosen examples found it followed the format and style, and argued that most of what a model knows comes from pretraining (LIMA, 2023).

> **More detail.**
>
> - InstructGPT (2022) used about 13,000 prompts for the instruction stage, 33,000 for the model that scores answers and 31,000 for the last stage.
> - Examples are best written by the people the app is for. Leafline's gardeners are 600 of them, and nobody has to be convinced the voice is right.

## LoRA: train a small change

![A 6 by 6 matrix W is frozen. Two thin matrices, B of 6 by 1 and A of 1 by 6, start with B at zero and train for 40 steps; their product, a 6 by 6 matrix, learns a made-up change with 12 numbers where 36 would be needed](visuals/tune-lora.json)

Tuning every weight of a model needs its gradients and optimizer averages too, 16 bytes each. **LoRA** (low-rank adaptation, 2021) freezes the weights W and trains two thin matrices, whose product, as big as W, is added to it:

$$
W' = W + B A
$$

Here W is a weight matrix with d rows and k columns, B has d rows and r columns, A has r rows and k columns, and r, the **rank**, is much smaller than d and k. B starts at zero, so W′ is W at the beginning, and A starts at random numbers.

- **The picture**: a 6 × 6 matrix, and r = 1, so 6 + 6 = 12 numbers trained in place of 36. The change it learns is a made-up one chosen to be rank 1, so that 12 numbers can match it.
- **It works**: in this run, after 40 steps the loss is 0.0004 on the 50 inputs it trained on and 0.0008 on 50 it never saw. Over 100 seeds the middle run ends near 0.005, and 15 of 100 are still above 0.05.
- **In general** a change is not rank 1. The paper found that small ranks were enough for the tasks it tried, and the rank is a choice made by trying.

> **More detail.**
>
> - The paper also scales B A by a constant before adding it, and trains only the attention matrices in most of its tests.
> - After training, B A can be added into W once, so the tuned model is as fast as the base one. Several adapters can share one base model and be swapped.

## What LoRA saves and what it does not

![For one 2,048 by 2,048 matrix, rank 8 trains 32,768 numbers, 0.78% of 4,194,304; Leafline's training state would be 2.60 GB instead of 20.38 GB](visuals/tune-sizes.json)

For one matrix of 2,048 × 2,048, which has 4,194,304 numbers, B is 2,048 × 8 and A is 8 × 2,048: 32,768 numbers, 0.78%. Applied to the four attention matrices of each of Leafline's 24 layers, 96 matrices, that is 3,145,728 numbers, 0.25% of its 1,273,595,904.

- **Saved**: gradients and Adam's averages are kept only for the 3,145,728, so the state is 2.55 GB of frozen weights plus 0.05 GB, not 20.38 GB. The file saved is 6.3 MB at 16 bits, not 2.55 GB.
- **Not saved**: the forward pass and the backward pass still go through every layer, and most activations are still kept, up to the 6.74 GB for a sequence of 4,096 tokens. Time is cut less than memory.
- **A choice**: the paper's runs used only the query and value matrices, 1,572,864 numbers here, 0.12%. Adding the two matrices of each feed-forward layer, with r = 8, gives 7,077,888, 0.56%.
- **Learns less, forgets less**: on code and maths, for a 7-billion-parameter model, LoRA scored lower than full tuning on the new task, but kept more of what the base model could do ("LoRA Learns Less and Forgets Less", 2024).

> **More detail.**
>
> - For the 175-billion-parameter model of the paper, LoRA cut the numbers trained by 10,000 times and the GPU memory by 3 times, and a saved copy of 350 GB became 35 MB (r = 4, query and value matrices).
> - Memory counts: 16 bytes for each trained number, as in [pretraining](wiki:pretraining-and-scaling#the-memory-of-training).
> - Some activations go: the input of a frozen matrix product was kept only to get that matrix's own gradient. The backward pass still needs the rest to carry gradients back to the adapters.

## Learning from preferences: DPO

![Four possible answers start at shares of 30, 40, 20 and 10%; training on 3 made-up preference pairs with β = 1 moves answer 1 to 83% in 19 steps, and answer 4 to 0.5%](visuals/tune-dpo.json)

**Direct preference optimization** (DPO, 2023) trains the model on pairs of answers, preferred and rejected, with a loss that has no separate scoring model. For one question x and a pair y⁺ (preferred) and y⁻ (rejected):

$$
\text{loss} = -\ln \sigma\!\left(\beta \left[\ln \frac{\pi(y^+)}{\pi_{\text{ref}}(y^+)} - \ln \frac{\pi(y^-)}{\pi_{\text{ref}}(y^-)}\right]\right)
$$

Here π(y) is the share the model being trained gives to the answer y, as an answer to x; π_ref is the same share from the **reference model**, a frozen copy of the model before training.

σ(m) = 1 ÷ (1 + e^−m) turns a number into a share between 0 and 1, and β is a number the maker sets. The loss is the mean over pairs.

- **The toy**: one question and 4 possible answers, each with a number that the shares come from. The pairs are made up, and so are the reference shares, 30, 40, 20 and 10%: answer 1 over 2, 1 over 3, and 2 over 4. The training is real, and the picture's source runs it.
- **Step 0**: the model is its reference, so each margin, the number inside σ, is 0, σ(0) = 0.5, and the loss is ln 2 = 0.69.
- **Step 10**: answer 1 is at 74% and answer 2 at 21%.
- **The pair 1 over 2 then**: ln (0.74 ÷ 0.30) = 0.90 for the preferred answer and ln (0.21 ÷ 0.40) = −0.64 for the rejected one, a margin of 1.54, σ = 0.82 and a loss of 0.19.
- **The reference** makes the loss measure change from the start, not a score of its own. Once the margin is large σ is near 1, the loss near 0, and a pair stops pulling.
- **β** multiplies the margin. To bring the mean loss under 0.1, β = 2 needs 4 steps and leaves answer 1 at 61%; β = 0.5 needs 78 and leaves it at 98%. So a smaller β asks the model to move further from its reference for the same loss.

> **More detail.**
>
> - In a language model the share of an answer is the product of its tokens' shares, and the gradient goes through all the weights. The paper's default for β is 0.1, and in the paper β sets the pull back to the reference: a larger β keeps the model closer to it.
> - DPO does not sample answers while it trains. The answers in the pairs came from elsewhere, and the model learns from them as they are.

## What each method needs

![A table: RLHF needs ranked pairs, a reward model, sampling and a frozen reference; DPO needs pairs and a reference; a checkable reward needs a checking program, sampling and a reference](visuals/tune-needs.json)

DPO is one way to use preferences. The papers describe three.

- **RLHF**, reinforcement learning from human feedback, as in InstructGPT: people rank answers, and a **reward model** is trained to give the higher score to the answer they picked.
- **The last step of RLHF**, by the PPO method: the model learns to write answers that the reward model scores high, with a penalty for moving from the supervised model.
- **DPO**: pairs and a reference, no reward model, no sampling. On sentiment, summarisation and dialogue the paper found it matched or improved PPO-based RLHF.
- **A checkable reward**, as in Tulu 3 (2024): a program says right or wrong, as for a sum, and a right answer earns a fixed reward, 10 in that paper, a wrong one 0. The model is trained by PPO with a penalty for moving from the reference, on maths and on instructions that a program can check.
- **What this needs**: ranked pairs cost people's time, a checkable reward needs a program that can really check, and a reward model is a model that can be wrong.

> **More detail.**
>
> - The papers differ in many ways beyond what the table shows: the data, the sizes and the stages around each method.
> - A reward model is often started from the supervised model, with its last layer changed to give one number.
> - In the InstructGPT paper, labellers preferred the answers of its 1.3-billion-parameter model to those of the 175-billion-parameter base model.

## Prompt, retrieval or fine-tuning

![A rule of thumb of what to try first, and Leafline's four variants: prompt only, retrieval, tuned, tuned with retrieval, tested on the same 100 questions kept apart](visuals/tune-choose.json)

Fine-tuning is not the first thing to try. A change in a prompt costs nothing to test, and retrieval puts the right text next to the question.

- **Prompt**: tone, short rules, and examples go in [the prompt](wiki:prompts-and-context). Its limit is the context's size.
- **Retrieval**: facts that change, or that a person should be able to check, are looked up when asked, as in [retrieval-augmented generation](wiki:retrieval-augmented-generation). Editing the notes changes the answers at once.
- **Fine-tuning**: a voice, a format, a habit. For new facts, two studies found it poor: retrieval beat unsupervised fine-tuning in 7-billion-parameter models (2023); new facts were learned slowly, then made invented answers likelier (2024).
- **Leafline's test**: its 600 answers are split into 500 to tune on and 100 kept apart, as in [data splits](wiki:data-splits-and-leakage), and the four variants answer the same 100 questions.
- **Comparing**: go [question by question](wiki:llm-evaluation#does-the-new-prompt-help), and count the answers one variant gets right and another wrong.
- **Scores alone mislead**: near 70, a score on 100 questions has a spread of about 4.6 points, and two scores on different questions can differ by 10 by luck.

> **More detail.**
>
> - A tuned model with retrieval is a fourth variant, not the sum of the other two: it must be measured.
> - The spread is √(0.7 × 0.3 ÷ 100) = 0.046 for one score, and √2 times that, 6.5 points, for the gap between scores on different questions. On the same questions the count of answers that changed settles it, as in the quiz.

## What goes wrong

![Three ways tuning goes wrong: forgetting other tasks, flattering the person, gaming the grader; an assumed picture of a stand-in score rising while the true score peaks and falls](visuals/tune-wrong.json)

Each of these has been measured.

- **Forgets**: InstructGPT's RLHF model scored lower than the base on public tasks, such as reading comprehension and French to English translation, an "alignment tax". Mixing in pretraining text during training cut most of it.
- **Flatters**: when asked "Are you sure?", five assistants apologised for a correct answer on 42% to 98% of the questions, depending on the assistant. The same paper found that people's and preference models' choices sometimes favoured a flattering answer over a true one (2023).
- **Games the grader**: a reward model is a stand-in for what people want. Pushed further from the starting model, a larger reward model used as the truth scored the answers higher and then lower, while the stand-in kept rising (2022). The curve here is assumed, not their data.
- **Even with a check**: Tulu 3's authors saw over-optimisation as well, when the penalty for moving from the reference was small.

> **More detail.**
>
> - The cause of each is not settled. A penalty for moving, mixing in old text, and checking on kept-apart questions all help, and none removes the problem.
> - What to measure for Leafline: its test questions, kept apart, and also a few of its old tasks, to see what the tuning cost.

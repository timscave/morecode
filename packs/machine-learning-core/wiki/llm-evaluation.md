+++
title = "Evaluating LLM systems"
topics = ["LLM applications"]
order = 4
+++

![With 5 of 5 right, the 95% interval for the share right is 57% to 100%; with 102 of 120 right, 78% to 90%](visuals/eval-small.json)

A new prompt or model can make answers better or worse, and a few good ones don't say which. A **test set** has known right answers, and is run every time. [Tidewell](wiki:llm-applications#the-heat-pump-company-in-these-lessons)'s has 120, and 102 of its answers were right.

- **Five of five** shows little: a system that is right 85% of the time gets all 5 right 44% of the time.
- **An interval** says which true rates fit what was seen. 5 questions leave most of the scale open; 120 narrow it to 78% to 90%.
- **What it assumes**: questions drawn like those staff ask, each on its own. The leads wrote Tidewell's, so it speaks for questions like theirs, not for the 6,000 a day.

> **More detail.**
>
> - The interval is the Wilson score interval at 95%. The exact one for 5 of 5 starts lower, at 47.8%. What a 95% interval means is in [Offline tests and A/B tests](wiki:offline-and-online-evaluation#split-at-random).
> - 6 of the 120 have no document that answers them: the right reply is “not known”.

## Scoring each part

![Retrieval, answer, format, cost and time are each scored for a question, and Tidewell's assumed results on the 120: the chunk found for 105 of 114, the answer right for 102 of 120](visuals/eval-parts.json)

One score for the whole answer says that something is wrong, not what. Each question is scored in five parts, so that a wrong answer can be traced, as [Retrieval-augmented generation](wiki:retrieval-augmented-generation#why-an-answer-is-wrong) traces Tidewell's 18.

- **Retrieval**: is the chunk with the answer among the 5? It needs the chunks each question comes with, as in [Measuring a search](wiki:vector-search#measuring-a-search).
- **Answer**: does it match the key? For a question with no document, the key is “not known”.
- **Format**: does it cite a chunk and parse, for the app that reads it?
- **Cost and time**: tokens in and out, and seconds as a percentile, as in [Serving models](wiki:model-serving#a-requests-50-ms).

> **More detail.**
>
> - The results are assumed. Of the 6 questions with no document, 2 got “not known” and 4 got an answer made up.
> - Of the 114 with a document, 9 were not found and 5 were found and not used: 100 right, and 2 more make the 102.

## A model as the grader

![People check a random 60 of the 120 graded answers: they agree with the model on 49 right and 5 wrong, and the model passes 4 wrong answers as right](visuals/eval-grader.json)

Checking 120 answers by hand takes people an afternoon each time. A model can grade them from the question, the key and the answer, but it makes mistakes of its own, so people check it on a sample.

- **Agreement**: 54 of 60, which is 90%.
- **By chance**: most answers are right, so 76.8% would agree anyway. Kappa, 0.57, is how much of the room above chance they use: (90 − 76.8) ÷ (100 − 76.8). See [Training data and labels](wiki:training-data-and-labels#two-people-one-claim).
- **Its errors**: it lets 4 of the 9 wrong answers through and drops 2 of the 51 right ones: on this sample the score reads 3 points too high.
- **After the check**: read every answer it marks wrong, and a sample of those it marks right, whenever the prompt, model or grader changes.

> **More detail.**
>
> - The counts are assumed. From 9 wrong answers, the share let through is known only between 19% and 73%: 4 of 9 could as well be 2 or 6. Draw more wrong answers.
> - On all 120: 102 × 49 ÷ 51 = 98 right marked right, and 18 × 4 ÷ 9 = 8 wrong marked right: 106.

## How a grader is fooled

![Three judges of 2023: a padded answer won 91.3%, 91.3% and 8.7% of 23 times, and the verdict survived a swap of the order 23.8%, 46.2% and 65.0% of 80 times; asking both ways costs two calls a pair](visuals/eval-fooled.json)

A model that grades has habits people don't share. One paper (2023) measured three: it can favour the longer answer, the first answer and its own answers. Its numbers are its own, for judges of its time.

- **Longer**: a list repeated in other words won against the original on 91.3% of 23 answers for two judges, and on 8.7% for the third.
- **First**: two similar answers, shown in both orders: the verdict stayed the same on 23.8% to 65.0% of 80 pairs.
- **Its own answers**: two judges gave their own model a win rate 10% and 25% higher than people did; a third did not. The paper says its data can't settle it.
- **Order, handled**: ask both ways, and call it a win only if both agree; the rest are ties. It costs twice the calls, 240 for 120 comparisons.

> **More detail.**
>
> - The judges A, B and C are Claude-v1, GPT-3.5 and GPT-4 of mid 2023, in “Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena”. Newer judges may differ: measure yours.
> - In the same paper GPT-4 agreed with people on 85% of the votes that were not ties, and people with each other on 81%.

## Does the new prompt help?

![A new prompt gets 108 of 120 right against 102: 98 right in both, 8 wrong in both, 10 fixed and 4 broken; the chance of a split of 10 and 4 or worse either way is 0.18](visuals/eval-paired.json)

The new prompt gets 108 right against 102: 6 more, but it fixed 10 answers and broke 4. Only those 14 say which prompt is better. The 106 that stayed the same say nothing.

- **If equal**: each of the 14 changes is a fair coin toss. This is the exact McNemar test, a binomial test on the changed answers.
- **The p**: a split of 10 and 4, or one more lopsided either way, comes up 0.18 of the time. That is far from 0.05.
- **To settle it**: with the 4 broken, 13 fixed would give p = 0.049.
- **It assumes**: each question on its own, and the same answer each time. Run the old prompt twice and count the answers that change by themselves.

> **More detail.**
>
> - 0.18 is 2 × (1 + 14 + 91 + 364 + 1001) ÷ 16,384. A change of 14 in 120 is 11.7%, so 28 changes need about 240 questions. The same 5 to 2 split at 20 and 8 gives 0.036.
> - Comparing the two scores' intervals instead throws away that the 120 questions are the same for both prompts.

## Choosing on the test set

![20 prompts all right 85 times in 100, scored on the 120: the best looks right 91 times in 100 there, and 85 on 120 new questions; 60 kept aside give an interval of 74% to 92%](visuals/eval-aside.json)

Try 20 prompts on the 120, keep the best, and its score is no longer a test: it was picked because it did well on those questions, luck included. [Data splits and leakage](wiki:data-splits-and-leakage#the-test-set-used-again-and-again) says it for models.

- **Assumed**: 20 prompts that are all right 85 times in 100. The best scores 91 on the 120 and 85 on new questions.
- **Compare**: the new prompt's 6 more answers, 5 points, are about what the best of 20 gains from choosing alone: 91 against 85.
- **Keep a part aside**: choose among prompts on 60 questions, and look once, for the one chosen, at the other 60.
- **The price**: 60 questions give a wider interval, 74% to 92%, against 78% to 90% for 120.

> **More detail.**
>
> - 91 is exact: the mean best of 20 draws of 120 questions at 85 in 100 is 108.9 right. Errors of different prompts are taken as independent; real ones fail on the same hard questions, which makes the effect smaller.

## From a thumb down to a test question

![An answer gets a thumb down and is logged; a person reads it, writes it as a question with its right answer, a second person checks it, and it joins the questions prompts are tuned on, 60 becoming 61](visuals/eval-loop.json)

A test set made once ages: about 30 of Tidewell's documents change a day, and its questions with them. Real questions that went wrong are good new ones.

- **Log** the question, the chunks, the answer and the prompt version with each thumb.
- **Read it**: was it wrong, and where? Not there, not found or not used.
- **Write it**: the right answer and the chunks that hold it, without names and addresses. It joins the questions prompts are tuned on, not the ones kept aside.
- **Know the bias**: a thumb says what went wrong, not how often, and most wrong answers get none. Read some ordinary questions too.

> **More detail.**
>
> - A question that came from a failure is likely to be hard, so a set grown only from thumbs down scores lower than the questions staff really ask.
> - [A support assistant](wiki:design-support-assistant#measuring-answers-nobody-labelled) measures chats that nobody labelled, and an [agent](wiki:ai-agents#ten-steps) is run on questions with known answers.

## Public benchmarks

![A benchmark is read before it is trusted: what it asks, how it scores, whether it is public, whether it matches your task; one check found some models up to 8% lower on new questions of the same kind](visuals/eval-public.json)

A public benchmark is a test set someone else wrote, for a task that may be nothing like Tidewell's. It can help short-list models. It can't say how one answers “E-417 on an Aurora 7?” from Tidewell's own bulletins.

- **What it says**: how a model does on its questions in their form, such as maths word problems.
- **Seen already**: public questions are on the web, so they may be in a model's training text.
- **A check**: a 2024 paper wrote new questions in the style of a maths benchmark. Some models scored up to 8% lower, and many little.
- **How to look**: read 20 questions, see how they are scored, ask if they are public, compare with your task. Then run your 120.

> **More detail.**
>
> - The GPT-3 paper (2020) looked for long overlaps (13-grams) between benchmarks and its training text, and scored again on the part without them. Its authors report that a bug had left some overlap in.
> - No ranking of models is given: a model's place on a benchmark changes in months.

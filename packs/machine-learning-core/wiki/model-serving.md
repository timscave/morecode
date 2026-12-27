+++
title = "Serving models"
topics = ["ML in production"]
order = 4
+++

![Three ways Borrowbench runs a model: ahead of time on the day's photos, on request for the rental check, and on the owner's phone, and what each gives up](visuals/serve-where.json)

A model can answer before it is asked, when it is asked, or on the device that holds it. [Borrowbench](wiki:ml-in-production#the-tool-rental-in-these-lessons) runs all three. The input, and when the answer is needed, decide which.

- **Ahead of time**: the day's 10,000 return photos are scored overnight, so the claims team opens a sorted queue. It works when the inputs are known beforehand.
- **On request**: the rental check needs this renter, this tool and this date. 500,000 renters × 60,000 tools make 30 billion pairs, and 10,400 are asked a day.
- **On the device**: the photo model on the owner's phone says "damaged?" with no network. It has to fit the phone.

> **More detail.**
>
> - The 60,000 tools are assumed. Answers made ahead of time are as old as the last run.
> - KServe, for one, wraps a model as a service on Kubernetes that scales with its traffic.
> - Tokens and caches of language models are in a later lesson, the lesson on making LLMs fast.

## A request's 50 ms

![A typical request takes 10 + 16 + 3 + 5 = 34 ms of the 50, a slow one 14 + 26 + 3 + 9 = 52, and a model twice as slow leaves a typical request at 50](visuals/serve-time.json)

The rental check has 50 ms from the tap to the answer, shared by reading features, the model, rules and the rest. A model that fits a typical request can still be too slow for the slowest.

- **Parts add up**: 10 + 16 + 3 + 5 = 34 ms of the 50.
- **The slow requests decide**: of 100,000 simulated requests the mean is 35.3 ms, and 1 in 100 takes 49.9 ms or more (the **p99**). 0.97% are over 50.
- **Percentiles of parts don't add up**: the parts' p99 are 20.1, 26.8, 4.8 and 12.7 ms, 64.4 in all, and the total's is 49.9.
- **A bigger model**: twice as slow, a typical request uses all 50 ms, and more than half miss it.

> **More detail.**
>
> - The times are assumed: each part is lognormal, and the four are independent, so they are rarely all slow at once. Where one busy machine slows them all, the total's p99 comes nearer to the sum.
> - Assumed: the 50 ms are counted on the server, from the request arriving to the answer leaving.

## One at a time, or in batches

![Latency of 16 requests: one at a time at 100 and at 333 a second, and in batches of 8 at the two speeds, with the waiting and computing of each](visuals/serve-batch.json)

A call to a model on a GPU has a fixed time, often large next to the time of one more request in it. A batch shares that time, and each request waits for the others to arrive.

- **Assumed**: a call takes 6 ms plus 1 ms for each request: 7 ms alone, 14 ms for 8.
- **Busy**: at 333 a second, single requests queue, and the 16th takes 67 ms. Batches of 8 stay under 35 ms and can do 571 a second, against 143.
- **Quiet**: at 100 a second, a batch makes each request wait for 7 others: 49 ms on average, against 7.
- **So** a server waits at most a set time for a batch to fill, and sends what it has.

> **More detail.**
>
> - **Throughput** is requests done in a second; **latency** is the time of one. Batching raises the first and can raise the second.
> - TensorFlow Serving's batching has `max_batch_size` and `batch_timeout_micros` for those two limits.

## A cheap model first

![5,000 tools near a renter go through a cheap model to 500 and a big model to the top 5: 30 ms, against 200 ms for the big model on all 5,000](visuals/serve-stages.json)

Scoring all 5,000 tools near a renter with the big model takes 200 ms. A cheap model keeps 500 and the big one orders them: 30 ms. The booked tool has to be among the 500, so that bounds the whole.

- **Cost**: 5,000 × 0.002 ms + 500 × 0.04 ms = 10 + 20 = 30 ms, against 5,000 × 0.04 = 200 ms. Both times per tool are assumed.
- **The bound**: in 300 simulated searches the booked tool is among the 500 in 77%, and in the top 5 of both models in 76%. It cannot be more.
- **The price**: the big model alone has it in the top 5 in 95%, at 200 ms. The pair gives up 19 points for 170 ms.
- **Measure the first stage** on its own, as the share of booked tools it keeps.

> **More detail.**
>
> - In 4 more runs of 150 searches, the cheap model kept 75% to 80%, the pair had 75% to 78%, and the big model alone 96% to 99%.
> - The search page is assumed to allow 40 ms for scoring. 200 ms does not fit, 30 does.

## Smaller models

![The photo model of 25 million weights: 100 MB at 32 bits, 25 MB at 8 bits, 100 MB with half the weights zero, 25 MB distilled; and when time falls](visuals/serve-small.json)

The photo model has 25 million weights, and the owner's phone allows 30 MB for it (assumed). There are three ways to a smaller model, each with its own limits.

- **Fewer bits**: a weight in 8 bits, not 32, takes a quarter of the space: 25 MB. Time depends on the hardware: it falls where the chip has fast 8-bit sums, and can rise on old hardware.
- **Fewer weights**: half of them set to zero leaves the file at 100 MB and the same sums. Time falls only if a kernel, or the shape of the model, uses the zeros.
- **A small model taught by a large one**: **distillation** trains the student on the large model's probabilities, not only on labels. Both photos are 1, and the large model says 0.95 and 0.60.

> **More detail.**
>
> - ONNX Runtime says of 8 bits that the gain depends on model and hardware. Its 8-bit scheme maps each weight with a scale and a zero point.
> - Some NVIDIA GPUs have kernels for 2 zeros in every 4 weights. The gain is smaller than half the sums removed.
> - Training with the 8 bits in mind, or tuning after distilling, can win back accuracy. Measure it on the photos it will meet.

## When the model is late

![A renter taps Book and the check gives the model 40 ms; when it has not answered, a rule answers in 1 ms and the request is approved at 41 ms](visuals/serve-late.json)

The check cannot wait for a slow model: the renter has 50 ms. It gives the model 40, and if nothing has come, a simple rule answers in 1 ms. The timeout leaves room for the fallback.

- **Timeout**: 40 ms for the model and 1 ms for the rule makes 41, within 50. See [timeouts](wiki:networking#timeouts-retries-and-backoff).
- **A fallback is a choice**: approve everyone, decline everyone, or a rule. Each has its cost, below.
- **Count them**: a rise in fallbacks says the model or its features got slower, before a renter notices.

> **More detail.**
>
> - About 1 request in 100 being late is an assumption, close to the 0.97% of the simulation.
> - Log which path answered. A request answered by the rule is not an example of what the model does.

## What the fallback costs

![For 100 late requests a day: approving all costs €40.40, declining all €288, and a simple rule €14.40](visuals/serve-cost.json)

Each fallback has a cost of its own. Take 100 late requests a day, 4 of them of the kind the check declines: a new renter asking for a tool worth over €400.

- **Approve everyone**: €40.40 in claims. That is 96 × 1 in 1,000 × €150, and 4 × 10 in 1,000 × €650.
- **Decline everyone**: €288, the €3 fee on each of the 96 others.
- **The rule**: decline new renters asking over €400, approve the rest: €14.40, the claims of the 96.
- **Borrowbench** uses the rule: the lowest of the three on these costs, and it keeps the declines where the check mostly makes them.

> **More detail.**
>
> - All the costs, the €150 and €650 a bad rental, the 1 in 1,000 and 10 in 1,000, and the €3 fee, are assumed.
> - Assumed: the rule finds exactly the 4 of the kind the check declines.
> - 100 a day is a nuisance. If half of all requests fall back, the model is what is broken: alert before it gets there.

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
> - Tokens and caches of language models are in [Making LLMs fast](wiki:llm-inference), which also covers [storing weights in fewer bits](wiki:llm-inference#fewer-bits).

## A request's 50 ms

![A typical request takes 4 + 8 + 14 + 3 = 29 ms of the 50; a late one waits for the model until 40 ms, and with the fallback and the usual rules ends at 44; with a model twice as slow, a typical request ends at 43 and 54 in 100 go to the fallback](visuals/serve-time.json)

The rental check has 50 ms from the tap to the answer, shared by reading features, the model, the usual rules and the rest. A typical request fits; the slowest may not. The check waits for the model until 40 ms after the request arrived, and then a fallback answers.

- **Parts add up**: 4 + 8 + 14 + 3 = 29 ms of the 50.
- **The slow requests decide**: of 100,000 simulated requests the mean is 30.1 ms, and 1 in 100 takes 43.2 ms or more (the **p99**). 0.97% reach the 40 ms before the model has answered.
- **Percentiles of parts don't add up**: the parts' p99 are 16.1, 24.5, 4.8 and 10.2 ms, 55.6 in all, and the total's is 43.2.
- **The deadline holds the end**: the check waits for the model until 40 ms after the request arrived. With no deadline, 56 of the 100,000 would end after 50 ms. With it, none does.
- **A bigger model**: twice as slow, a typical request has its answer just at 40 ms, and 54 in 100 go to the fallback. With no deadline, 22 in 100 would be over 50.

> **More detail.**
>
> - The times are assumed: each part is lognormal, and the four are independent, so they are rarely all slow at once. Where one busy machine slows them all, the total's p99 comes nearer to the sum.
> - A part that is very slow now and then, in 1 request in 200 say, has a p99 that hides it, and three such parts together put the total's p99 well above the sum of theirs. Measure the total.
> - Assumed: the 50 ms and the 40 are counted on the server, from the request arriving, to the answer leaving.

## One at a time, or in batches

![Latency of 16 requests, each the sum of its waiting and its computing: one at a time at 100 and at 333 a second, and in batches of 8 at the two speeds](visuals/serve-batch.json)

A call to a model on a GPU has a fixed time, often large next to the time of one more request in it. A batch shares that time, and its first requests wait for the others to arrive.

- **Assumed**: a call takes 6 ms plus 1 ms for each request: 7 ms alone, 14 ms for 8.
- **Busy**: at 333 a second, single requests queue, and the 16th takes 67 ms. Batches of 8 stay at or under 35 ms and can do 571 a second, against 143.
- **Quiet**: at 100 a second, the first request of a batch waits for the 7 others: 84 ms, and the 8 average 49, against 7 one by one.
- **So** a server waits at most a set time for a batch to fill, and sends what it has.

> **More detail.**
>
> - **Throughput** is requests done in a second; **latency** is the time of one. Batching raises the first and can raise the second.
> - TensorFlow Serving's batching has `max_batch_size` and `batch_timeout_micros` for those two limits.

## A cheap model first

![5,000 tools near a renter go through a cheap model to 500 and a big model to the top 5: 30 ms, against 200 ms for the big model on all 5,000; the scores are assumed](visuals/serve-stages.json)

Scoring all 5,000 tools near a renter with the big model takes 200 ms. A cheap model keeps 500 and the big one orders them: 30 ms, as in [video recommendations](wiki:design-recommendations#model). The booked tool has to be among the 500, so that bounds the whole.

- **Cost**: 5,000 × 0.002 ms + 500 × 0.04 ms = 10 + 20 = 30 ms, against 5,000 × 0.04 = 200 ms. Both times per tool are assumed.
- **The bound**: in 1,000 simulated searches, with scores made up for the picture, the booked tool is among the 500 in 80%, and in the top 5 of both models in 79%. It cannot be more.
- **The price**: the big model alone has it in the top 5 in 97%, at 200 ms. The pair gives up 18 points for 170 ms.
- **Measure the first stage** on its own, as the share of booked tools it keeps.

> **More detail.**
>
> - The scores are assumed: the booked tool sits 4.5 above the average, and the cheap model's reading of a tool is noisier than the big one's. A real pair is measured, not drawn.
> - Another run of 500 searches, with another seed, gives numbers within 3 points of these.
> - The search page is assumed to allow 40 ms for scoring. 200 ms does not fit, 30 does.

## Smaller models

![The photo model of 25 million weights: 100 MB at 32 bits, 25 MB at 8 bits, 100 MB with half the weights zero, 25 MB distilled; and when time falls](visuals/serve-small.json)

The photo model has 25 million weights, and the owner's phone allows 30 MB for it (assumed). There are three ways to a smaller model, each with its own limits.

- **Fewer bits**: a weight in 8 bits, not 32, takes a quarter of the space: 25 MB. Time depends on the hardware: it falls where the chip has fast 8-bit sums, and can rise on old hardware.
- **Fewer weights**: half of them set to zero leaves the file at 100 MB when stored dense, with the same sums. Time falls only if a kernel, or the shape of the model, uses the zeros.
- **A small model taught by a large one**: a student with a quarter of the weights, 6.25 million, is 25 MB at 32 bits. **Distillation** trains it on the large model's probabilities, not only on labels. Both photos are labelled damaged, and the large model says 0.95 for one and 0.60 for the other.

> **More detail.**
>
> - ONNX Runtime says of 8 bits that the gain depends on model and hardware. Its 8-bit scheme maps each weight with a scale and a zero point.
> - Some NVIDIA GPUs have kernels for 2 zeros in every 4 weights. NVIDIA reports, for one ResNeXt-101 model on an A100, up to 20% faster at larger batch sizes, not twice as fast.
> - Training with the 8 bits in mind, or tuning after distilling, can win back accuracy. Measure it on the photos it will meet.

## When the model is late

![A renter taps Book and the check waits for the model until 40 ms; when it has not answered, a simple fallback rule answers in 1 ms and the usual rules follow, so the request is approved at about 44 ms](visuals/serve-late.json)

The check cannot wait for a slow model: the renter has 50 ms. It waits until 40 ms after the request arrived, which covers the rest and the features too. If nothing has come, a simple rule, the **fallback**, answers in 1 ms, and the usual rules take 3 more: 44 ms.

- **Deadline**: 40 ms from the request arriving, for all that comes before the usual rules. 40 + 1 + 3 = 44, within 50. See [timeouts](wiki:networking#timeouts-retries-and-backoff).
- **A fallback is a choice**: approve everyone, decline everyone, or a rule. Each has its cost, below.
- **Count them**: a rise in fallbacks says the model or its features got slower, before a renter notices.

> **More detail.**
>
> - In the simulation of the first section, 0.97% of requests reach the deadline, and none ends after 50 ms. About 1 request in 100 being late is the assumption below: 104 of the 10,400 a day.
> - Log which path answered. A request answered by the rule is not an example of what the model does.

## What the fallback costs

![For 104 late requests a day: approving all costs €41 in claims, declining all €312 in fees, and a simple rule €27, €15 of claims and €12 of fees](visuals/serve-cost.json)

Each fallback has a cost of its own. Take 104 late requests a day, 1 in 100 of the 10,400, with 4 of them of the kind the check declines: a new renter asking for a tool worth over €400. Late requests are assumed to be like all requests.

- **Approve everyone**: €41 in claims. That is 100 × 1 in 1,000 × €150, and 4 × 10 in 1,000 × €650.
- **Decline everyone**: €312, the €3 fee lost on each of the 104, the 4 included.
- **The rule**: decline new renters asking over €400, approve the rest: €15 in claims of the 100, and €12 of fees on the 4: €27.
- **Borrowbench** uses the rule: the lowest of the three on these costs, and it declines the requests the check would decline.

> **More detail.**
>
> - All the costs, the €150 and €650 a bad rental, the 1 in 1,000 and 10 in 1,000, and the €3 fee, are assumed.
> - Assumed: the rule finds exactly the 4 of the kind the check declines, and the late ones have the same mix of renters as the rest.
> - 104 a day is a nuisance. If half of all requests fall back, the model is what is broken: alert before it gets there.

+++
title = "Case studies"
topics = ["Case studies"]
overview = "Whole machine learning designs, worked through the way an interview goes"
+++

![The six steps of a machine learning case study, from what to predict to the deep dives](visuals/cases-steps.json)

Each case study is one interview question: here is a business, design the model that helps it. The sections before this one teach the parts. Here they are put together, and each choice comes with its cost and the option it beat.

- **Try it first.** Take 45 minutes and a blank page before you read on.
- **Ask before you model.** Who uses the answer, how fast, and what each kind of mistake costs.
- **Start simple.** A rule or a small model first, and say what would make you replace it.

> **More detail.**
>
> - Each design has a made-up company of its own, with numbers you can work with. They are assumptions, and each page says which.
> - The pipelines, stores and queues around a model are in the case studies of [System design](wiki:case-studies) and [Data engineering](wiki:data-case-studies), such as [the feature store](wiki:design-feature-store). These pages link to them.
> - Your design can differ from ours and still be right. Compare the reasons.

## The designs

- [Design fraud detection](wiki:design-fraud-detection): one payment in a thousand, 100 ms to answer, and labels that come weeks later.
- [Design delivery time estimates](wiki:design-delivery-eta): a time that is better early than late, a range that has to hold, and a new city with no past.
- [Design video recommendations](wiki:design-recommendations): 20 of 20 million videos in 200 ms, what to reward, and a model that learns from what it showed.
- [Design ad click prediction](wiki:design-ad-click-prediction): a chance that is money, millions of pages, and an ad an hour old.
- [Design visual search](wiki:design-visual-search): what similar means, a shopper's photo against a studio one, and fifty million images in 200 ms.
- [Design content moderation](wiki:design-content-moderation): views of harmful posts, people and a model deciding together, and a threshold for each harm.
- [Design a support assistant](wiki:design-support-assistant): answers with their source or a person, refunds decided in code, and chats nobody labelled.
- [Design document extraction](wiki:design-document-extraction): a field better empty than wrong, people where the checks fail, and suppliers never seen before.

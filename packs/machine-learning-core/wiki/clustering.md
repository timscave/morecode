+++
title = "Clustering"
topics = ["Classical models"]
order = 7
+++

![48 Potlark subscribers by the share of veggie dishes they cook and their cooking time, both scaled, and three centers that move until no subscriber changes group, with the inertia falling from 86.1 to 8.3](visuals/cluster-kmeans.json)

**Clustering** puts alike rows in groups, with no label to learn from. [Potlark](wiki:classical-models#the-company-in-these-lessons) has no column for the kind of cook a subscriber is, and wants to know if there are kinds. **k-means** asks for k groups and repeats two steps.

$$
\text{inertia} = \sum_i \lVert x_i - c_{g(i)} \rVert^2
$$

Here xᵢ is subscriber i's row, g(i) the group they are in, c the group's center, the mean of its rows, and the sum runs over all subscribers.

- **Start**: pick k = 3 subscribers at random as the centers.
- **Assign**: each subscriber joins the group of the nearest center.
- **Move**: each center goes to the mean of its group.
- **Repeat** until no subscriber changes group. The inertia never rises: here 86.1, 45.0, 40.5, 37.1, 29.1, 12.7, 9.1, 8.3, in 4 moves.
- **Scale first**, with the rows' mean and spread, as the distances decide the groups.

> **More detail.**
>
> - These 48 subscribers are made up: 3 kinds of cooks, 16 of each, in two columns, the share of veggie dishes and the minutes spent cooking. Real rows have more columns.
> - k is our choice. The next sections are about choosing it and about when k-means is the wrong tool.
> - k-means also makes the lists of an approximate [vector index](wiki:vector-search#searching-a-few-lists).

## A good start and a bad start

![k-means started from three subscribers at random, two of them alike, ends with one group of 32 at inertia 38.2; started with k-means++ it ends with one group for each kind of cook at 8.3](visuals/cluster-start.json)

k-means finds **a** place where the inertia stops falling, not the lowest. Where it ends depends on the centers it starts with.

- **A bad start**: with two of the three first centers among the quick cooks (little veggie, short cooking time), it stops after 4 moves at inertia 38.2: one group of 32 holds the veggie and family cooks, and the quick cooks are split 8 and 8.
- **k-means++**: the first center at random, then each next one drawn with a chance that grows with its squared distance to the nearest center chosen. It picks one cook of each kind and stops at 8.3 after 1 move.
- **How often**: over 1,000 starts of each, random starts ended at 8.3 in 784 and k-means++ in 968; the others ended in worse places.
- **So run it several times** and keep the lowest inertia. Inertia compares runs with the same k only.

> **More detail.**
>
> - scikit-learn's `KMeans` uses k-means++ and, by default, one run for it (10 for random starts). Its k-means++ is a greedy version, and all 1,000 of its starts reached 8.3 here.
> - The bad start shown is not rare: 216 of 1,000 random starts ended in a worse place.

## How many groups

![Inertia and silhouette for k from 1 to 8, for 48 subscribers in 3 kinds of cooks and for 48 with no groups at all](visuals/cluster-count.json)

k is a choice, and the data do not give it. Two hints plot something for each k, using the best of 20 k-means++ starts.

- **The elbow**: the lowest inertia found falls as k grows, and falls less where more groups stop paying. For the three kinds of cooks it fell to 0.41 of its value at k = 1 with k = 2, and to 0.09 with k = 3, then barely.
- **The silhouette**: for a subscriber, how much nearer their own group is than the nearest other one, from −1 to 1. Averaged, it was highest at k = 3, 0.75, against 0.59 at k = 2 and 0.65 at k = 4.
- **With no groups at all**, 48 subscribers spread evenly, the inertia fell smoothly, and the silhouette was between 0.39 and 0.46: a mean of 0.46 is not proof that there are groups.

$$
s = \frac{\text{other} - \text{own}}{\max(\text{own}, \text{other})}
$$

Here s is one subscriber's silhouette, own their mean distance to the rest of their own group, and other their mean distance to the nearest other group.

> **More detail.**
>
> - Both are hints. The elbow is often not sharp, and a silhouette can favor 2 groups when there are 3.
> - The better test is the use: does Potlark do something different for each group?

## Groups that are not round

![60 subscribers in two curved bands: k-means cuts across them, with 11 in the wrong band, and DBSCAN follows each band](visuals/cluster-shapes.json)

k-means assumes groups that are round and of about the same size, and returns k groups whatever the data. Inertia is a distance to a center, so it cannot follow a band.

- **Two curved bands** of 30 subscribers: k-means with k = 2 (the best of 20 random starts) has an inertia of 51.1, lower than the 68.0 of the bands as groups, and puts 11 subscribers in the wrong one.
- **DBSCAN** follows them: groups of 29 and 30, and 1 subscriber left out as noise. It needs no k but has two settings of its own.
- **eps matters**: for these bands, eps = 0.35 broke them into 3 small groups and left half of the 60 subscribers as noise. The eps = 0.51 used here lets 4 subscribers in 5 be core points.

> **More detail.**
>
> - The bands are a made-up shape: cooks in two columns would not form arches. It shows what k-means cannot follow, not a verdict on it: for round groups it is fast and good.
> - Other methods exist for other shapes, and each makes its own assumption.

## DBSCAN

![54 subscribers: a ring of eps around one of them, the core points, a cluster growing from one core point, the three clusters and 7 noise points, and what a smaller and a larger eps do](visuals/cluster-dbscan.json)

**DBSCAN** has two settings: **eps**, a distance, and **min_samples**, how many subscribers within eps (itself included) make a **core** point. A cluster grows from a core point through the core points near it. Those no cluster reaches are **noise**.

- **eps = 0.57**, picked so that about 4 in 5 subscribers are core points, with min_samples = 5: 43 of 54 are. They form clusters of 17, 16 and 14 with 4 **border** points (near a core point, but not one); 7 are noise.
- **Smaller**: at 0.3 the clusters are 15, 15 and 9, and 15 are noise, 7 of them family cooks, who are spread wider.
- **Larger**: at 0.8 the quick and family cooks run together into one cluster of 34, and only 4 are noise.
- **Groups of different density** are the weak point: one eps cannot be right for a tight group and for a spread-out one.

> **More detail.**
>
> - There is no k to choose, and DBSCAN says which subscribers are odd, but the two settings are as hard to choose.
> - eps is a distance, so the columns are [scaled](wiki:features#which-models-need-scaling) first, and a value from one table does not carry over to another.

## Is a clustering useful?

![Three groups made on 600 subscribers, named from what they cook, and how many of 600 others cancelled in each: 3.5%, 10.6% and 13.7%](visuals/cluster-useful.json)

Groups are only a use when they hold up and when they mean something. Three checks, on data the groups did not use.

- **Stable**: on 600 other subscribers, 599 get the same group from the first centers as from centers of their own.
- **Named from their columns**: quick cooks (15% veggie, 25 minutes), veggie cooks (78%, 38) and family cooks (40%, 54). A group that can be named says what Potlark could do for it.
- **A difference that matters**: of the 600 others, 3.5% of the quick cooks cancelled, 10.6% of the veggie cooks and 13.7% of the family cooks. The quick cooks cancel least; the other two are close in this draw (24 and 20 cancels).
- **This sample** cancelled 8.7%, not Potlark's 1 in 10.

> **More detail.**
>
> - The cancel chances are assumed: 5%, 8% and 19% by kind. With them, 600 others separate the veggie and family cooks in about 8 draws in 10 (82 of 100, an exact test below 0.05); this draw does not.
> - The cancel column was kept out of making the groups, so it can judge them. A group's name is ours: other columns give other groups.

+++
title = "Vector search"
topics = ["LLM applications"]
order = 2
+++

![An engineer's question becomes a point among twelve of Tidewell's job notes, its distance to each is measured, and the three nearest, all about icing, are the answer](visuals/vector-question.json)

**Vector search** finds the texts whose vectors are nearest to a question's vector. At [Tidewell](wiki:llm-applications#the-heat-pump-company-in-these-lessons), our example company, an engineer types a fault in their own words, and notes of past visits with that fault come back.

- **Embedding model**: turns a text into a vector, 768 numbers at Tidewell. The question and the notes go through the same model.
- **Nearest**: by distance, or by cosine similarity, the closeness of two directions.
- **k nearest**: the search returns the k closest, here 3, in order.
- **Exact search**: measures the distance to every vector. Right every time, and slow on 10 million.

> **More detail.**
>
> - The pictures use made-up vectors of 2 numbers and the plain distance between points. For vectors of length 1, which many embedding models give, the nearest by distance are the nearest by cosine too.
> - Tidewell's 10 million vectors of 768 numbers take 30.7 GB as 4-byte numbers. Exact search reads all of them for every question.

## Exact and approximate search

![59 job notes: exact search computes all 59 distances, while HNSW walks from an entry note down three layers of links and reaches the nearest after 24](visuals/vector-hnsw.json)

An **approximate** index finds most of the nearest vectors with far less work. **HNSW** links each vector to a few near ones, in layers, and a question walks the links towards it, from a few vectors on the top layer down to all of them.

- **Layers**: every note is on the bottom layer, about 1 in 3 also on the next, and so on up. Long hops first, short ones last.
- **The walk**: step to the linked note nearest the question, until no link is nearer, then go down a layer.
- **ef**: how many of the nearest found so far it keeps while walking the bottom layer. More is slower and finds more.
- **Not always right**: on this graph, a walk keeping 1 found the nearest note for 74% of 1,000 questions, and keeping 8, 97%.

> **More detail.**
>
> - The picture's graph is built as HNSW builds one, with M = 3 links a note on the upper layers and 6 on the bottom one. A new note links to its nearest few; the paper also prefers links in different directions, which is left out.
> - The walks of 1 and 8 compute 18 and 26 distances on average, against 59. On 10 other graphs of 59 notes, keeping 8 found the nearest at least 95% of the time on 8 of them, and 74% on the worst.
> - HNSW is from the paper "Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs". It is fastest when the whole graph fits in memory.

## Searching a few lists

![k-means puts 40 notes into 3 lists; a question near a border is compared with the 3 centers, searched in the nearest list only, and then in two](visuals/vector-ivf.json)

**IVF** cuts the vectors into lists with k-means, each list around its center. A question is compared with the centers, then only with the vectors of the few nearest lists: the **probes**.

- **1 probe**: 3 + 13 = 16 distances, and this question's nearest note is missed: it is just over the border.
- **2 probes**: 3 + 13 + 17 = 33 distances, of 40, and found.
- **On 1,000 questions**: 1 probe found the nearest note 93% of the time on these 40 notes, 2 probes every time.
- **Lists**: a real index has thousands, so a few probes read a small share of the vectors.

> **More detail.**
>
> - The centers are learned from the vectors there are. When new texts are about other things, the lists grow uneven and the centers are trained again.
> - IVF needs less memory than HNSW, and a list can hold its vectors compressed. Its search is fast when the probes are few.

## Recall against speed

![Measured on an IVF index of 4,000 made-up vectors: 1 probe computes 161 distances a question and finds 68% of the exact 10 nearest, 4 probes 487 and 94%, exact search 4,000 and all](visuals/vector-recall.json)

An approximate index is tuned on one curve: how much of the exact answer it finds against how much work it does. A setting is picked for the recall the application needs, then the speed follows.

- **Recall@10 against exact search**: of the 10 vectors exact search returns, the share the index returns too.
- **1 probe**: 161 distances a question, 68%. **4 probes**: 487 distances, 94%. **Exact**: 4,000, all of them.
- **Two kinds of recall**: this one says how close the index comes to exact search. A retriever's recall@k, [below](#measuring-a-search), says how many relevant texts it finds.

> **More detail.**
>
> - The curve is measured in the picture's source: 4,000 made-up vectors of 8 numbers in 40 lists, and 100 questions not among them. A distance is counted for each center and each vector compared.
> - 12 probes found 99.9% for 1,335 distances. The last few percent cost the most.
> - Time is not counted here. A real index also reads memory or disk, and runs on many cores.

## Words and vectors together

![The engineer types E-417, frozen solid: a word search finds the two chunks with the code, the vectors find notes about ice, and reciprocal rank fusion puts bulletin 31 first](visuals/vector-hybrid.json)

Vectors find the meaning, and miss exact codes: a fault code or a part number is a rare string that the embedding hardly marks. A word search finds those. **Hybrid search** runs both and merges their lists.

$$
\text{RRF}(d) = \sum_{i} \frac{1}{c + r_i(d)}
$$

Here d is a chunk, rᵢ(d) its rank in list i (1 for the first), and c a constant, 60, so that being 1st or 2nd in one list counts little more than being 3rd.

- **BM25**: a word score. A rare word counts more, a word said again counts less each time, and long chunks a little less.
- **RRF**, reciprocal rank fusion: ranks are added, not scores, as a BM25 score and a cosine are not on one scale.
- **The result**: bulletin 31, 1st for words and 3rd for vectors, gets 1/61 + 1/63 = 0.0323 and comes first.

> **More detail.**
>
> - The picture computes BM25 with its usual settings (k1 = 1.2, b = 0.75) on the 8 chunks, and the cosine on made-up vectors of 3 numbers. A word search reads an [inverted index](wiki:database-indexing#inverted-indexes).
> - RRF and its constant 60 are from the paper "Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods".
> - Another way adds the two scores, each scaled to 0 to 1, with weights. It needs the weights tuned on graded questions.

## Measuring a search

![One question's 5 results and their grades: recall@3 0.67, recall@5 1.00, reciprocal rank 1, and NDCG@5 2.39 divided by 3.13, 0.76](visuals/vector-measures.json)

A search is measured on questions whose relevant chunks are known, each graded by a person. Tidewell's engineering leads graded the chunks for 120 questions.

$$
\text{DCG@}k = \sum_{i=1}^{k} \frac{g_i}{\log_2(i + 1)}
$$

Here k is how many results count, gᵢ the grade of the result at rank i (its gain), and 1 / log₂(i + 1) the discount: 1 at rank 1, 0.5 at rank 3.

- **recall@k**: the share of the relevant chunks in the first k. 2 of 3 in the first 3, 0.67; all 3 in 5.
- **Reciprocal rank**: 1 over the rank of the first relevant result, here 1. **MRR** is its mean over the questions.
- **NDCG@k**: DCG divided by the DCG of the best order, 2.39 / 3.13 = 0.76. It rewards the best chunks placed first.
- **Grades**: 2 has the answer, 1 helps, 0 doesn't. Here the chunk with the answer came 3rd.

> **More detail.**
>
> - MRR of this question and two others whose first relevant result came 2nd and 4th: (1 + 1/2 + 1/4) / 3 = 0.58.
> - Another common gain is 2^g − 1 instead of g: 3, 1 and 0, so the best chunks weigh more.
> - recall@k doesn't care about the order inside the k, and the reciprocal rank looks at one result only. NDCG looks at all k.

## Filters, updates and deletes

![An engineer's question about overtime pay among chunks only managers may read: filtered after the search, 2 of 5 are left; before it, 5 for 45 distances; during it, 5 for 33](visuals/vector-filters.json)

Many questions come with a condition: one model of heat pump, or only what the asker may read. An index built for nearness handles conditions, updates and deletes less well than a table does.

- **After the search**: the 5 nearest, then the filter. 3 were managers' only, so 2 are left.
- **Before**: exact search on the 45 allowed chunks, 5 found. Fast when few are allowed.
- **During**: the walk goes through every chunk but keeps only allowed ones: 5 found for 33 distances.
- **Permissions are checked at search time**, from the asker's groups, so a chunk an engineer may not read never reaches the model.

> **More detail.**
>
> - A delete in HNSW usually marks the vector: searches step through it but don't return it, until the graph is repaired or built again. An update is a delete and an insert.
> - Elasticsearch applies a `filter` given inside its `knn` clause during the search, and one outside it after the search.
> - Permissions copied onto chunks have to change when a person's groups or a document's readers do. Row rules are taught in [Privacy and access](wiki:privacy-and-access#row-and-column-rules).

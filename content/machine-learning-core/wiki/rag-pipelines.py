"""Two pipelines: documents go in ahead of time, questions come out at once, through the same
embedding model and the same index."""

from visuals import at, column, scene, still

ingest = scene(wide=(340, 260))
ingest.part("docs", "file", at(80, 60), name="Documents", note="20,000 + job notes")
ingest.part("chunks", "file", at(250, 60), name="Chunks", note="10 million")
ingest.part("embed", "server", at(250, 190), name="Embedding model")
ingest.part("index", "database", at(80, 190), name="Search index", note="text, source, readers")
ingest.wire("split", "docs", "chunks")
ingest.wire("vectors", "chunks", "embed")
ingest.wire("store", "embed", "index")

ask = scene(wide=(340, 390))
ask.part("question", "phone", at(80, 60), name="Question")
ask.part("embed", "server", at(250, 60), name="Embedding model", note="the same one")
ask.part("index", "database", at(250, 190), name="Search index", note="with the asker's groups")
ask.part("prompt", "file", at(80, 190), name="Prompt", note="question + 5 chunks")
ask.part("model", "server", at(80, 320), name="Language model")
ask.part("answer", "phone", at(250, 320), name="Answer", note="with its sources")
ask.wire("q", "question", "embed")
ask.wire("search", "embed", "index")
ask.wire("found", "index", "prompt")
ask.wire("read", "prompt", "model")
ask.wire("write", "model", "answer")

still(
    "Documents in, ahead of time: split, embedded and stored with their source and readers. Questions out, at once: embedded by the same model, searched as the asker, answered from 5 chunks.",
    column(ingest.draw(now=["split", "vectors", "store"]), title="Documents in", note="when a document is added or changed"),
    column(ask.draw(now=["q", "search", "found", "read", "write"]), title="Questions out", note="6,000 times a day"),
)

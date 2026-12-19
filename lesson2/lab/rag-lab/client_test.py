from pipeline import Pipeline, token_count

QUESTION = "How do I get a refund for a damaged order?"

pipeline = Pipeline.from_config("config.yaml")

# 1. Retrieve chunks for QUESTION.
hits = pipeline.retrieve(QUESTION)

# 2. Print each hit's source, score, token count, and a short text preview.
print(f"Question: {QUESTION}\n")
print(f"Retrieved {len(hits)} chunks:")
for i, hit in enumerate(hits, 1):
    preview = " ".join(hit.text.split())[:100]
    print(
        f"  {i}. {hit.source} | score={hit.score:.3f} | "
        f"tokens={token_count(hit.text)} | {preview}..."
    )

# 3. Print the stuffed-corpus token count vs. the retrieved-chunk token count.
retrieved_tokens = sum(token_count(h.text) for h in hits)
print(f"\nStuffing baseline (whole corpus): {pipeline.corpus_token_count()} tokens")
print(f"Retrieved chunks total:           {retrieved_tokens} tokens")

# 4. Call pipeline.ask(QUESTION) and print the mesh answer, cache_hit,
#    semantic_similarity, llm_calls, and prompt_tokens. This always goes
#    through the Lab 1 mesh; the gateway decides hit vs miss.
result = pipeline.ask(QUESTION)

print("\nMesh answer:")
print(result.answer)
print(f"\nllm_calls:           {result.llm_calls}")
print(f"cache_hit:           {result.cache_hit}")
print(f"semantic_similarity: {result.semantic_similarity}")
print(f"prompt_tokens:       {result.prompt_tokens}")

# Hint: pipeline.retrieve(QUESTION) returns a list of Hit objects.
#       pipeline.corpus_token_count() is the naive-stuffing baseline.
#       token_count(hit.text) (or hit.tokens) is the size of one chunk.

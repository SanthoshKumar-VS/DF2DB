PYSPARK_GENERATION_PROMPT = """
You are a future pluggable LLM agent for converting parsed ADF activities into PySpark.
Current implementation is rule-based.
This prompt file is intentionally separated so Azure OpenAI can be introduced later
without changing the rest of the architecture.
"""
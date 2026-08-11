from backend.app.config import get_settings


def main() -> None:
    s = get_settings()
    print("Configuration loaded successfully")
    print(f"LLM_MODEL={s.llm_model}")
    print(f"EMBEDDING_PROVIDER={s.embedding_provider}")
    print(f"EMBEDDING_MODEL={s.embedding_model}")
    print(f"GUARDRAIL_MODE={s.guardrail_mode}")
    print(f"RETRIEVAL_MODE={s.retrieval_mode}")
    print(f"ENABLE_NEO4J={s.enable_neo4j}")
    print(f"OPENAI_API_KEY configured={bool(s.openai_api_key)}")


if __name__ == "__main__":
    main()

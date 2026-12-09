from elasticsearch import AsyncElasticsearch

from app.core.config import settings


es_client: AsyncElasticsearch | None = None


async def connect_elasticsearch():

    global es_client

    if es_client is not None:
        return

    es_client = AsyncElasticsearch(
        hosts=[settings.ELASTICSEARCH_URL],
        api_key=settings.ES_API_KEY,
        request_timeout=30,
        max_retries=3,
        retry_on_timeout=True,
    )

    try:
        is_connected = await es_client.ping()

        if not is_connected:
            raise RuntimeError(
                "Unable to connect to Elastic Cloud."
            )

        print("Elastic Cloud connected successfully.")

    except Exception:
        await es_client.close()
        es_client = None
        raise


async def close_elasticsearch():

    global es_client

    if es_client is not None:
        await es_client.close()
        es_client = None


def get_elasticsearch_client() -> AsyncElasticsearch:

    if es_client is None:
        raise RuntimeError(
            "Elasticsearch client is not initialized."
        )

    return es_client
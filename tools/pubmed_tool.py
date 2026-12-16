import httpx
import xml.etree.ElementTree as ET

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
)


def is_retryable_error(error: BaseException) -> bool:

    if isinstance(
        error,
        (httpx.TimeoutException, httpx.NetworkError)
    ):
        return True

    if isinstance(error, httpx.HTTPStatusError):

        return error.response.status_code in (
            429, 500, 502, 503, 504
        )

    return False


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=10
    ),
    retry=retry_if_exception(is_retryable_error),
    reraise=True
)
async def make_request(
    client: httpx.AsyncClient,
    url: str,
    params: dict
) -> httpx.Response:

    response = await client.get(url, params=params)

    response.raise_for_status()

    return response


async def search_pubmed(
    query: str,
    max_results: int = 5
) -> list[dict]:

    """
    Search PubMed for biomedical research papers.

    Args:
        query: Biomedical research search query.
        max_results: Maximum number of papers to retrieve.
    """

    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

    max_results = max(1, min(max_results, 20))

    async with httpx.AsyncClient(timeout=30) as client:

        # Search request with retry
        search_response = await make_request(
            client,
            f"{base_url}/esearch.fcgi",
            params={
                "db": "pubmed",
                "term": query,
                "retmax": max_results,
                "retmode": "json",
                "sort": "relevance"
            }
        )

        paper_ids = search_response.json()[
            "esearchresult"
        ]["idlist"]

        if not paper_ids:
            return []

        # Fetch request with independent retry
        fetch_response = await make_request(
            client,
            f"{base_url}/efetch.fcgi",
            params={
                "db": "pubmed",
                "id": ",".join(paper_ids),
                "retmode": "xml"
            }
        )

    root = ET.fromstring(fetch_response.text)

    papers = []

    for article in root.findall(".//PubmedArticle"):

        pmid = article.findtext(".//PMID")

        title_element = article.find(".//ArticleTitle")

        title = (
            "".join(title_element.itertext())
            if title_element is not None
            else ""
        )

        abstract = " ".join(
            "".join(element.itertext())
            for element in article.findall(".//AbstractText")
        )

        year = article.findtext(
            ".//JournalIssue/PubDate/Year"
        )

        papers.append({
            "pmid": pmid,
            "title": title,
            "year": year,
            "abstract": abstract,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        })

        print(f"Retrieved PubMed paper: {title}")

    return papers
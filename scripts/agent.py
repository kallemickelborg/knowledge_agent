from multiprocessing import context
import yaml
import os
import json
from pathlib import Path
from models import UserConfig, ContentItem, Summary, Trend, NotionPayload, Interest
from exa_py import Exa
from dotenv import load_dotenv
from typing import List, Optional

load_dotenv()
INDEX_PATH = Path("output/content_index.json")


def load_index():
    if INDEX_PATH.exists():
        with open(INDEX_PATH, "r") as f:
            return set(json.load(f).get("urls", []))
    return set()


def save_index(urls):
    with open(INDEX_PATH, "w") as f:
        json.dump({"urls": list(urls)}, f, indent=2)


class ExaSearchTool:
    def __init__(self):
        self.exa = Exa(os.getenv("EXA_API_KEY"))

    def search(self, query: str, domain: Optional[List[str]] = None, start_published_date: Optional[str] = None):
        search_params = {
            "query": query,
            "type": "neural",
            "num_results": 100,
            "highlights": True,  # TODO: Make this configurable
        }

        if domain:
            search_params["include_domains"] = domain

        if start_published_date:
            search_params["start_published_date"] = start_published_date

        return self.exa.search_and_contents(**search_params).results


class KnowledgeAgent:
    def __init__(self, config_path: str = "user_config.yaml"):
        self.config = self._load_config(config_path)
        self.raw_content = []
        self.filtered_content = []
        self.summary = None
        self.trends = []
        self.notion_payloads = []
        self.seen_urls = load_index()

    def _load_config(self, path: str) -> UserConfig:
        with open(Path(__file__).parent / path, "r") as f:
            data = yaml.safe_load(f)
        return UserConfig(**data)

    def collect_and_ingest(self, use_domains=True, start_published_date: Optional[str] = None):
        tool = ExaSearchTool()
        total_before = len(self.raw_content)
        for interest in self.config.interests:
            query = f"{interest.topic}: {interest.description}"
            domains = interest.domain if use_domains else None
            results = tool.search(query, domains, start_published_date)
            count = 0
            for r in results:
                if r.url in self.seen_urls:
                    continue
                item = ContentItem(
                    title=r.title,
                    url=r.url,
                    content=" ".join(r.highlights or []),
                    source_type="exa",
                    relevance_score=getattr(r, "score", None),
                    interest=interest,
                    domain=interest.domain,
                )
                self.raw_content.append(item)
                self.seen_urls.add(r.url)
                count += 1
            print(f"[DEBUG] Ingested {count} new items for interest: {interest.topic}")
        print(
            f"[DEBUG] Total items ingested this run: {len(self.raw_content) - total_before}"
        )
        print(f"[DEBUG] Total items in raw_content: {len(self.raw_content)}")
        save_index(self.seen_urls)

    def filter_and_rank(self):
        print("DEBUG: Entered filter_and_rank")
        filters = self.config.filters
        exclude_keywords = set(filters.get("exclude_keywords", []))
        min_score = filters.get("min_relevance_score", 0)
        filtered = []
        for idx, item in enumerate(self.raw_content):
            print(
                f"DEBUG: Processing idx={idx}, interest={item.interest.topic}, title={item.title}"
            )
            text = (item.title + " " + item.content).lower()
            if any(kw.lower() in text for kw in exclude_keywords):
                print(f"DEBUG: Excluded by keyword: {item.title}")
                continue
            if item.relevance_score is not None and item.relevance_score < min_score:
                print(f"DEBUG: Excluded by score: {item.title}")
                continue
            filtered.append(item)
        self.filtered_content = filtered

    def fetch_full_content_for_filtered(self):
        from exa_py import Exa
        import os

        exa = Exa(os.getenv("EXA_API_KEY"))
        urls = [str(item.url) for item in self.filtered_content]
        if not urls:
            print("[DEBUG] No URLs to fetch full content for.")
            return
        print(f"[DEBUG] Fetching full content for {len(urls)} articles...")
        results = exa.get_contents(urls, text=True)
        url_to_text = {r.url: getattr(r, "text", "") for r in results.results}
        for item in self.filtered_content:
            full_text = url_to_text.get(str(item.url), None)
            if full_text:
                item.content = full_text
        print("[DEBUG] Full content updated for filtered articles.")

    def summarize_articles(self):
        from agno.agent import Agent
        from agno.models.openai import OpenAIChat

        agent = Agent(model=OpenAIChat(id="gpt-4o-mini"))
        summarized = []
        for idx, item in enumerate(self.filtered_content):
            try:
                user_context = (
                    self.config.context.get("user_context", "")
                    if self.config.context
                    else ""
                )
                example_response = (
                    item.interest.example_response
                    if item.interest and hasattr(item.interest, "example_response")
                    else ""
                )
                prompt = (
                    f"Explain in just 100 words why the following article is relevant to the user's interest and context. "
                    f"Be terse and pithy. Only draw conclusions based on what is actually in the article and the user's interest context. "
                    f"Do not make assumptions or overgeneralize. Focus on clear insights, takeaways, or useful information.\n\n"
                    f"Here's an example of how the response should look like: '{example_response}'\n\n"
                    f"User interest context: {user_context}\n"
                    f"Article title & content: {item.title}: {item.content}"
                )
                print(f"[DEBUG] Summarizing idx={idx}, title={item.title}")
                print(f"[DEBUG] Prompt for idx={idx}:\n{prompt}\n")
                resp = agent.run(prompt)
                if hasattr(resp, "output"):
                    summary = resp.output.strip()
                elif hasattr(resp, "content"):
                    summary = resp.content.strip()
                else:
                    summary = str(resp).strip()
            except Exception as e:
                print(
                    f"[ERROR] Summarization failed for idx={idx}, title={item.title}: {e}"
                )
                summary = ""
            summarized.append(
                {
                    "topic": item.interest.topic if item.interest else None,
                    "title": item.title,
                    "url": str(item.url),
                    "summary": summary,
                    "relevance_score": item.relevance_score,
                }
            )

        with open("output/summarized_content.json", "w") as f:
            import json

            json.dump(summarized, f, indent=2)
        print(
            f"[DEBUG] Saved {len(summarized)} summarized articles to summarized_content.json"
        )

    def trend_detect(self):
        # TODO: Detect trends in summarized content
        pass

    def to_notion_payload(self):
        # TODO: Prepare Notion payloads
        pass

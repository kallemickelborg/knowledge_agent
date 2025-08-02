from agent import KnowledgeAgent
import json
import argparse
from datetime import datetime, timedelta


def to_serializable(obj):
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    elif hasattr(obj, "dict"):
        return obj.dict()
    elif isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    elif hasattr(obj, "__str__"):
        return str(obj)
    else:
        return str(obj)


def main():
    parser = argparse.ArgumentParser(description="Knowledge Agent CLI")
    parser.add_argument(
        "--no-domain",
        action="store_true",
        help="Ignore domain filtering and search all sources.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit the number of articles processed (for testing)",
    )
    parser.add_argument(
        "--weekly",
        action="store_true",
        help="Filter results to only include articles published in the last 7 days",
    )
    parser.add_argument(
        "--daily",
        action="store_true",
        help="Filter results to only include articles published in the last 24 hours",
    )
    args = parser.parse_args()

    if args.weekly and args.daily:
        parser.error("--weekly and --daily cannot be used together")

    start_published_date = None
    if args.weekly:
        start_published_date = (datetime.now() - timedelta(days=7)).isoformat()
        print(f"[DEBUG] Filtering to articles published after: {start_published_date}")
    elif args.daily:
        start_published_date = (datetime.now() - timedelta(days=1)).isoformat()
        print(f"[DEBUG] Filtering to articles published after: {start_published_date}")

    agent = KnowledgeAgent()
    agent.collect_and_ingest(
        use_domains=not args.no_domain,
        start_published_date=start_published_date
    )
    print("Raw content count:", len(agent.raw_content))
    if agent.raw_content:
        print("Sample raw titles:", [item.title for item in agent.raw_content[:3]])
    agent.filter_and_rank()
    print("Filtered content count:", len(agent.filtered_content))
    if agent.filtered_content:
        print(
            "Sample filtered titles:",
            [item.title for item in agent.filtered_content[:3]],
        )

    # Limiter args
    if args.limit is not None:
        agent.filtered_content = agent.filtered_content[: args.limit]
        print(f"[DEBUG] Limiting to {args.limit} articles for testing.")

    # Save filtered content to JSON (robust serialization)
    with open("output/filtered_content.json", "w") as f:
        json.dump(
            [to_serializable(item) for item in agent.filtered_content], f, indent=2
        )

    # Agent tooling workflow
    agent.fetch_full_content_for_filtered()
    agent.summarize_articles()
    agent.trend_detect()
    agent.to_notion_payload()


if __name__ == "__main__":
    main()

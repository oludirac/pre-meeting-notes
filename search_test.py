from dotenv import load_dotenv
from tavily import TavilyClient
import os

load_dotenv()

tavily_api_key = os.getenv("TAVILY_API_KEY")

if not tavily_api_key:
    print("TAVILY_API_KEY not found in .env")
    exit()

client = TavilyClient(api_key=tavily_api_key)


def search_tavily(query, max_results=3):
    response = client.search(
        query=query,
        max_results=max_results,
    )

    return response.get("results", [])


def print_results(category, results):
    print("\n" + "=" * 80)
    print(category.upper())
    print("=" * 80)

    if not results:
        print("No results found.")
        return

    for index, result in enumerate(results, start=1):
        title = result.get("title", "No title")
        url = result.get("url", "No URL")
        content = result.get("content", "No content")

        print(f"\n{index}. {title}")
        print(url)
        print(content)
        print("-" * 80)


def main():
    company_name = input("Company name: ")

    search_plan = {
        "Company overview": f"{company_name} official website products services customers",
        "Recent company news": f"{company_name} recent news announcements",
        "Industry trends": f"{company_name} industry trends market challenges",
        "Related case studies": f"{company_name} case study customer success automation software",
        "Likely business needs": f"{company_name} business challenges operations sales customer service",
    }

    for category, query in search_plan.items():
        results = search_tavily(query)
        print_results(category, results)


if __name__ == "__main__":
    main()
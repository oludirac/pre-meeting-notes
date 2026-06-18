from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from tavily import TavilyClient
from pathlib import Path
from datetime import date
import os
import json
import re

load_dotenv()

# ----------------------------
# Settings
# ----------------------------

MODEL_NAME = "gpt-4.1-mini"
MAX_RAW_CONTENT_LENGTH = 3000
MAX_SEARCH_RESULTS_PER_QUERY = 3
MAX_SEARCH_QUERIES = 6

# ----------------------------
# API setup
# ----------------------------

openai_api_key = os.getenv("OPENAI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

if not openai_api_key:
    print("OPENAI_API_KEY not found in .env")
    exit()

if not tavily_api_key:
    print("TAVILY_API_KEY not found in .env")
    exit()

openai_client = OpenAI(api_key=openai_api_key)
tavily_client = TavilyClient(api_key=tavily_api_key)


def call_json_model(prompt, system_message):
    """
    Call GPT and expect JSON back.
    """

    try:
        response = openai_client.chat.completions.create(
            model=MODEL_NAME,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": system_message + " Return JSON only.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )

        content = response.choices[0].message.content
        return json.loads(content)

    except OpenAIError as error:
        raise RuntimeError(f"OpenAI API error: {error}")

    except json.JSONDecodeError:
        raise RuntimeError("GPT returned invalid JSON.")

    except Exception as error:
        raise RuntimeError(f"Unexpected error while calling GPT: {error}")


def call_text_model(prompt, system_message):
    """
    Call GPT and expect plain text back.
    """

    try:
        response = openai_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": system_message,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )

        return response.choices[0].message.content

    except OpenAIError as error:
        raise RuntimeError(f"OpenAI API error: {error}")

    except Exception as error:
        raise RuntimeError(f"Unexpected error while calling GPT: {error}")


def analyse_sales_context(meeting_context):
    """
    Turn the prospect company and meeting description into structured sales context.
    """

    prompt = f"""
You are analysing a B2B sales meeting request.

Meeting context:
{meeting_context}

Extract the sales context.

Work out:
- the prospect company
- what the seller is offering
- why the meeting is happening
- what type of sales meeting this is
- what the seller needs to understand before the meeting
- likely pain hypotheses
- buying triggers to investigate
- useful discovery angles
- things to avoid

If something is not explicit, infer carefully from the wording.
If the seller offer is unclear, infer the most likely offer from the meeting context.

JSON format:
{{
  "prospect_company": "",
  "meeting_type": "",
  "seller_offer": "",
  "meeting_reason": "",
  "primary_goal": "",
  "likely_buyer": "",
  "prospect_industry": "",
  "research_priorities": [],
  "pain_hypotheses": [],
  "buying_triggers_to_investigate": [],
  "discovery_angles": [],
  "questions_to_answer": [],
  "things_to_avoid": []
}}
"""

    return call_json_model(
        prompt=prompt,
        system_message="You analyse B2B sales meeting context and turn it into a focused research plan.",
    )


def plan_sales_searches(meeting_context, sales_context):
    """
    Ask GPT to create focused web search queries for the sales meeting.
    """

    current_year = date.today().year

    prompt = f"""
You are planning web searches for a B2B sales meeting prep tool.

Current year:
{current_year}

Meeting context:
{meeting_context}

Sales context:
{json.dumps(sales_context, indent=2)}

Create {MAX_SEARCH_QUERIES} useful web search queries.

The searches should help the seller understand:
- what the prospect company does
- official products, services, customers, and positioning
- recent company news, growth, hiring, partnerships, or operational signals
- the prospect's industry and current market pressures
- likely pain points related to what the seller is offering
- relevant case studies or proof points from similar companies
- buying triggers the seller should listen for

Rules:
- Return JSON only.
- Keep each query short and search-engine friendly.
- Include at least 2 prospect-company-specific searches.
- Include at least 2 industry or pain-point searches.
- Include at least 1 case study or proof-point search.
- Use current-year or recent searches where useful.
- Prefer official company pages, careers pages, press releases, trusted news, and credible industry sources.
- Avoid vague searches likely to return generic marketing blogs.
- Do not include quotation marks around the queries unless genuinely useful.

JSON format:
{{
  "queries": [
    "query 1",
    "query 2",
    "query 3",
    "query 4",
    "query 5",
    "query 6"
  ]
}}
"""

    data = call_json_model(
        prompt=prompt,
        system_message="You create focused web search queries for B2B sales research.",
    )

    queries = data.get("queries", [])

    if not isinstance(queries, list) or not queries:
        raise RuntimeError("GPT did not return a valid list of search queries.")

    return queries[:MAX_SEARCH_QUERIES]


def is_bad_url(url):
    """
    Filter out pages that are usually weak for meeting research.
    """

    bad_terms = [
        "terms",
        "privacy",
        "cookie",
        "login",
        "sign-in",
        "signin",
        "register",
        "cart",
        "checkout",
    ]

    url_lower = url.lower()

    for term in bad_terms:
        if term in url_lower:
            return True

    return False


def run_search(query, max_results=MAX_SEARCH_RESULTS_PER_QUERY):
    """
    Run one Tavily search and ask for raw page content where available.
    """

    try:
        response = tavily_client.search(
            query=query,
            max_results=max_results,
            include_raw_content=True,
        )

        return response.get("results", [])

    except Exception as error:
        print(f"Search failed for query: {query}")
        print(f"Reason: {error}")
        return []


def run_all_searches(queries):
    """
    Run every search query and collect clean results.
    """

    all_results = []
    seen_urls = set()

    for query in queries:
        print(f"\nSearching: {query}")

        results = run_search(query)

        for result in results:
            url = result.get("url", "")

            if not url:
                continue

            if url in seen_urls:
                continue

            if is_bad_url(url):
                continue

            seen_urls.add(url)

            all_results.append(
                {
                    "query": query,
                    "title": result.get("title", ""),
                    "url": url,
                    "content": result.get("content", ""),
                    "raw_content": result.get("raw_content", ""),
                }
            )

    return all_results


def format_results_for_prompt(search_results):
    """
    Turn search results into a readable block of text for GPT.
    Raw content is limited so the prompt does not get too large.
    """

    formatted_results = ""

    for index, result in enumerate(search_results, start=1):
        raw_content = result.get("raw_content", "")

        if raw_content:
            raw_content = raw_content[:MAX_RAW_CONTENT_LENGTH]
        else:
            raw_content = "No raw page content available."

        formatted_results += f"""
Result {index}
Search query: {result["query"]}
Title: {result["title"]}
URL: {result["url"]}
Snippet: {result["content"]}
Page content:
{raw_content}
"""

    return formatted_results


def write_sales_brief(meeting_context, sales_context, search_results):
    """
    Ask GPT to turn the search results into a sales meeting brief.
    """

    formatted_results = format_results_for_prompt(search_results)
    prospect_company = sales_context.get("prospect_company", "Prospect")

    prompt = f"""
You are creating a B2B sales meeting brief.

Meeting context:
{meeting_context}

Sales context:
{json.dumps(sales_context, indent=2)}

Search results:
{formatted_results}

Your task:
Create a practical sales meeting brief from the search results.

Rules:
- Use only the provided search results.
- Do not invent facts.
- Separate evidence from interpretation.
- If a claim comes from a weak or unclear source, say "Unverified from search results".
- Prefer official company sources, careers pages, press releases, trusted news, and credible industry sources.
- Be cautious with random blogs, scraped company profiles, social media posts, and market report pages.
- Include source URLs beside important claims.
- Shape the brief around what the seller is offering and why the meeting was booked.
- Do not produce a generic company profile.
- Every section should help the seller run a better sales conversation.
- Avoid generic filler.
- Avoid hype words like cutting-edge, seamless, leverage, delve, game-changing.
- Keep it concise, specific, and practical.

Use this structure:

# Sales Meeting Brief: {prospect_company}

## 1. Meeting objective

## 2. Prospect snapshot

## 3. Why they might care about this offer

## 4. Relevant company signals

## 5. Industry context

## 6. Likely pain points

## 7. Buying triggers to listen for

## 8. Discovery questions

## 9. Possible objections

## 10. Suggested opening line

## 11. Suggested next step

## 12. Risks, uncertainties, or weak claims

## 13. Sources
"""

    return call_text_model(
        prompt=prompt,
        system_message="You turn web research into concise B2B sales meeting briefs.",
    )


def edit_sales_brief(meeting_context, sales_context, draft_brief):
    """
    Final editor stage.
    Tightens the draft into a meeting-ready sales note.
    """

    prospect_company = sales_context.get("prospect_company", "Prospect")

    prompt = f"""
You are editing a B2B sales meeting brief so it is useful before a real sales call.

Meeting context:
{meeting_context}

Sales context:
{json.dumps(sales_context, indent=2)}

Draft brief:
{draft_brief}

Your task:
Rewrite the draft into a sharper final version.

Rules:
- Do not add new facts.
- Do not invent claims.
- Keep source URLs attached to important claims.
- If a claim sounds weak, vague, or based on an unclear source, move it to "Risks, uncertainties, or weak claims".
- Make the brief specific to what the seller is offering and why the meeting was booked.
- Remove generic filler.
- Fix awkward spacing or formatting caused by extracted page text.
- Keep it concise but useful.
- Use plain, natural wording.
- Focus on likely pains, buying triggers, discovery questions, possible objections, and a useful opener.
- Avoid hype words like cutting-edge, seamless, leverage, delve, game-changing.

Use this structure:

# Sales Meeting Brief: {prospect_company}

## 1. Meeting objective

## 2. Prospect snapshot

## 3. Why they might care about this offer

## 4. Relevant company signals

## 5. Industry context

## 6. Likely pain points

## 7. Buying triggers to listen for

## 8. Discovery questions

## 9. Possible objections

## 10. Suggested opening line

## 11. Suggested next step

## 12. Risks, uncertainties, or weak claims

## 13. Sources
"""

    return call_text_model(
        prompt=prompt,
        system_message="You edit B2B sales meeting briefs into concise, practical final versions.",
    )


def save_brief(prospect_company, brief):
    """
    Save the final brief as a Markdown file.
    """

    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    clean_name = prospect_company.strip().lower()
    clean_name = re.sub(r"[^a-z0-9]+", "_", clean_name)
    clean_name = clean_name.strip("_")

    if not clean_name:
        clean_name = "sales_meeting"

    file_path = output_dir / f"{clean_name}_sales_brief.md"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(brief)

    return file_path


def main():
    prospect_company_input = input("Prospect company: ").strip()
    meeting_context = input("Meeting context: ").strip()

    if not prospect_company_input:
        print("Prospect company cannot be empty.")
        return

    if not meeting_context:
        print("Meeting context cannot be empty.")
        return

    full_context = f"Prospect company: {prospect_company_input}\nMeeting context: {meeting_context}"

    try:
        print("\nAnalysing sales context...")
        sales_context = analyse_sales_context(full_context)

        # The company entered by the user is the source of truth.
        sales_context["prospect_company"] = prospect_company_input

        prospect_company = sales_context.get("prospect_company", "unknown")

        print("\nSales context:")
        print(json.dumps(sales_context, indent=2))

        print("\nPlanning searches...")
        queries = plan_sales_searches(full_context, sales_context)

        print("\nSearch plan:")
        for query in queries:
            print(f"- {query}")

        print("\nRunning searches...")
        search_results = run_all_searches(queries)

        print(f"\nCollected {len(search_results)} search results.")

        if not search_results:
            print("No useful search results found.")
            return

        print("\nWriting draft brief...")
        draft_brief = write_sales_brief(full_context, sales_context, search_results)

        print("\nEditing final brief...")
        final_brief = edit_sales_brief(full_context, sales_context, draft_brief)

        file_path = save_brief(prospect_company, final_brief)

        print("\n" + "=" * 80)
        print(final_brief)
        print("=" * 80)

        print(f"\nBrief saved to: {file_path}")

    except RuntimeError as error:
        print(f"\nError: {error}")

    except KeyboardInterrupt:
        print("\nStopped by user.")


if __name__ == "__main__":
    main()
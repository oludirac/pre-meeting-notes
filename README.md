# meeting-brief-generator

AI-powered B2B sales meeting brief generator — turns a company name and meeting context into a structured research brief using OpenAI and Tavily.

## Why I Built It

I do a lot of company research for sales outreach, meeting prep, founder outreach, and business development. Notes from websites, LinkedIn, Companies House, news articles, CRM records, and general research can get messy quickly.

This tool gives me a repeatable way to move from a company name and meeting context to a clean brief I can use before a call. It is designed to support preparation, not replace judgement.

## What Problem It Solves

Before a B2B call, the useful information is often spread across several places. The hard part is not only finding information, but turning it into something structured enough to act on.

This project helps by:

- clarifying the meeting context
- planning focused research queries
- collecting web research through Tavily
- asking OpenAI to write a structured brief
- keeping weak or uncertain claims separate from stronger findings
- saving the final brief as Markdown

## How It Works

The current workflow is:

1. The user enters a prospect company.
2. The user enters the meeting context.
3. The script uses OpenAI to analyse the sales context.
4. The script uses OpenAI to plan focused web search queries.
5. Tavily runs the searches and returns web results.
6. OpenAI turns the research into a draft meeting brief.
7. OpenAI edits the draft into a cleaner final brief.
8. The app saves the final brief as a Markdown file in `outputs/`.

The current version researches through the Tavily API. It does not accept a long pasted research note block as a separate input field, and it does not currently save a JSON output file.

## Key Features

- Command-line workflow
- OpenAI-powered meeting context analysis
- Tavily web search integration
- Search query planning based on the meeting context
- Source-aware Markdown brief generation
- Basic filtering for low-value URLs such as login, privacy, cookie, and checkout pages
- Separate final editing step to tighten the brief
- Generated briefs saved locally in `outputs/`

## Tech Stack

- Python
- OpenAI API
- Tavily API
- `python-dotenv`
- Markdown output

## API Requirements

This project needs two API keys:

- `OPENAI_API_KEY` for model calls
- `TAVILY_API_KEY` for web search

The model is currently set in `main.py`:

```python
MODEL_NAME = "gpt-4.1-mini"
```

You can change this value if you want to use a different OpenAI model.

Each run may use paid API calls through OpenAI and Tavily, depending on your account plans and usage.

## Folder Structure

```text
meeting-brief-generator/
|-- main.py              # Main CLI application
|-- search_test.py       # Small Tavily search test script
|-- outputs/             # Generated Markdown briefs
|-- .env                 # Local API keys, not committed
|-- .env.example         # Example environment variables
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

The `.env` file should stay local. It is ignored by Git.

## How To Run

Run the main script:

```bash
python main.py
```

You will be prompted for:

```text
Prospect company:
Meeting context:
```

The final Markdown brief will be saved to the `outputs/` folder.

## Example Command Session

```text
Prospect company: Acme Ltd
Meeting context: Preparing for a discovery call about improving outbound sales process, CRM hygiene, and follow-up consistency.
```

## Example Input

```text
Prospect company: Fortus
Meeting context: Preparing for a call about sales process, gate automation, customer needs, and possible growth priorities.
```

## Real Example Output

Below is a shortened excerpt from a real generated Fortus brief:

```markdown
# Pre-Meeting Brief: fortus

## 1. Meeting goal
Prepare for a sales advisor interview focused on Fortus's gate automation division. Gain a clear understanding of Fortus's gate automation business, market context, customer needs, company positioning, and relevant sales challenges.

## 2. Company snapshot
- Fortus is a security distributor and integrator in Ireland and the UK, with experience across gate automation, CCTV, fire safety, access control, intruder alarms, and locks.
- The gate automation division, branded Fortus Gate Automation, provides automated gate solutions including sliding gates, swing gates, and barrier systems.
- The company appears to support installer partners with local stock, training, technical support, and product guidance.

## 5. Likely priorities
- Strengthening the installer partner network.
- Growing sales by matching products to client needs.
- Providing strong pre-sales and post-sales technical support.
- Building trust through honest advice and reliable product support.

## 6. Likely pain points or buying triggers
- Customers want assurance around durability and ease of installation.
- Commercial and industrial customers may have stronger security and access control requirements.
- Buyers may need reliable after-sales support for maintenance, troubleshooting, and upgrades.

## 8. Smart questions to ask
- How does Fortus tailor its sales approach across residential, commercial, and industrial gate automation segments?
- How does Fortus support Sales Advisors when technical objections come up during the sales cycle?
- What feedback do installers give most often about customer needs in gate automation?

## 9. Risks, uncertainties, or weak claims
- Some company numbers were not disclosed in the available sources.
- Market size projections vary across sources.
- No direct case studies for Fortus gate automation were found in the available search results.

## 11. Sources
- https://fortusgateauto.com/about
- https://fortusgateauto.com
- https://www.fortus.ie/solutions
```

## Example Output Sections

The generated brief currently follows this structure:

- Meeting objective
- Prospect snapshot
- Why they might care about this offer
- Relevant company signals
- Industry context
- Likely pain points
- Buying triggers to listen for
- Discovery questions
- Possible objections
- Suggested opening line
- Suggested next step
- Risks, uncertainties, or weak claims
- Sources

## Data Quality And Hallucination Control

The brief is only as good as the inputs and search results available to the model.

The prompt asks the model to:

- use only the provided search results
- avoid inventing facts
- separate evidence from interpretation
- mark weak claims as unverified
- keep source URLs attached to important claims
- move uncertain details into the risks or weak claims section

The output should be treated as a research aid. It helps organise information before a call, but it should not be used as a source of truth without checking the underlying sources.

## Privacy Notes

This tool sends the meeting context and research content to external APIs.

Do not paste confidential customer data, private CRM notes, personal data, internal strategy, or sensitive commercial information unless you are allowed to send that data to OpenAI and Tavily.

For sensitive work, remove private details before running the tool.

## Current Limitations

- The app depends on both OpenAI and Tavily API access.
- Research quality depends on the search results returned by Tavily.
- The current version saves Markdown only.
- It does not currently save the structured sales context as JSON.
- It does not have a separate pasted-notes input field.
- It does not provide PDF export.
- Source citations are included as URLs, but there is no formal citation manager.
- The CLI is built for one company at a time.

## Troubleshooting

If `OPENAI_API_KEY not found in .env` appears:

- Check that `.env` exists in the project root.
- Check that the key is named `OPENAI_API_KEY`.

If `TAVILY_API_KEY not found in .env` appears:

- Check that `.env` includes `TAVILY_API_KEY`.
- Check that the Tavily key has been copied correctly.

If Python cannot import a package:

- Make sure the virtual environment is activated.
- Run `pip install -r requirements.txt` again.

If no useful search results are found:

- Try a clearer company name.
- Add more detail to the meeting context.
- Check that the company has enough public information available.

## Before Publishing To GitHub

Before pushing this repo publicly:

- Confirm `.env` is not committed.
- Check that `outputs/` does not contain private company research.
- Decide whether generated briefs should stay ignored or be included as examples.
- Remove any real customer data from local test files.
- Confirm the project installs cleanly from `requirements.txt`.
- Run the script once with non-sensitive test input.

## Future Improvements

- Add PDF export
- Add Streamlit interface
- Add CRM integration
- Add batch mode for multiple companies
- Add source citations
- Add optional pasted-notes input alongside web research
- Save structured JSON outputs for downstream use

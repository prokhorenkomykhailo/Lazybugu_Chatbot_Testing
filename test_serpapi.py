import json
import requests

API_URL = "https://serpapi.com/search"
API_KEY = "986b6c7c9099e54b47483f429b6611da02ef1608a28a889acd66fbb80d8c53d5"

questions = [
    "Ar gali man pateikti zalgirio sudeti? ir kas yra siuo metu traumuoti?",
    "Kokios bus sekancios eurolygos varzybos?",
    "Kokiuose sios vasaros sporto ivykiuose zais lietuvos atstovai?",
    "Kokie sporto ivykiai nusimato sia vasara?",
    "Kiek meilutytei metu?",
    "Kokios bendroves lietuvoje turi oficialia losimu licenzija?",
    "Koki didziausia welcome bonusa galiu rasti lazybugu?",
    "Ar galetum rekomenduoti bendrove kur galeciau pastatyti uz zalgirio komanda?",
    "Geriausios bendroves zirgu statymui priimancio UK zaidejus?",
    "Kur ger geriausias bonusas statant uz lietuviska krepsini?",
    "Kas traumuoti sekanciose Ryto varzybose?",
    "Kokios komandos dalyvauja LKL? Isvardink sarasa",
    "Penkiu paskutiniu UFC sunkiasvoriu cempionu sarasas (pavardes)",
    "Sekanti UFC kova del cempiono titulo kada bus ir kas kausis?",
    "artimiausias UFC renginys",
    "Koks sekantis uefa cempionu lygos macas sia savaite?"
]

headers = {
    "accept": "application/json"
}

OUTPUT_FILE = "serpapi_results.txt"


def summarize_serpapi_response(payload: dict) -> str:
    segments = []

    # AI overview (Gemini summary that Google exposes via SerpAPI)
    ai_overview = payload.get("ai_overview", {})
    if ai_overview:
        overview_text = []
        content = ai_overview.get("content", [])
        for chunk in content:
            if isinstance(chunk, dict) and chunk.get("text"):
                overview_text.append(chunk["text"].strip())
        if overview_text:
            segments.append("AI overview: " + " ".join(overview_text))

    # Answer box / instant answers
    answer_box = payload.get("answer_box")
    if answer_box:
        answer = answer_box.get("answer") or answer_box.get("snippet")
        if answer:
            sections = [answer]
            if answer_box.get("snippet_highlighted_words"):
                highlights = ", ".join(answer_box["snippet_highlighted_words"])
                sections.append(f"(highlights: {highlights})")
            segments.append("Answer box: " + " ".join(sections))

    # Knowledge graph description
    knowledge_graph = payload.get("knowledge_graph")
    if knowledge_graph:
        kg_description = knowledge_graph.get("description")
        if kg_description:
            title = knowledge_graph.get("title", "Knowledge graph")
            segments.append(f"{title}: {kg_description}")

    # Structured sports schedule if present
    sports_results = payload.get("sports_results", {}).get("games", [])
    if sports_results:
        lines = []
        for game in sports_results[:5]:
            teams = ", ".join(team.get("name", "Unknown team") for team in game.get("teams", []))
            tournament = game.get("tournament", "Tournament TBD")
            lines.append(f"{game.get('date', 'Date TBD')} {game.get('time', '')} - {tournament}: {teams}")
        segments.append("Sports schedule: " + " | ".join(lines))

    # Top stories / news carousels
    top_stories = payload.get("top_stories") or payload.get("news_results")
    if top_stories:
        stories = []
        for story in top_stories[:5]:
            title = story.get("title", "No title")
            date = story.get("date") or story.get("snippet", "")
            source = story.get("source") or story.get("news_site", "")
            stories.append(f"{title} ({source}): {date}")
        segments.append("News digest: " + " | ".join(stories))

    # Organic search snippets
    organic_results = payload.get("organic_results", [])
    if organic_results:
        snippets = []
        for res in organic_results[:8]:
            title = res.get("title", "No title")
            snippet = res.get("snippet", "No snippet")
            display = res.get("displayed_link") or res.get("link", "No URL")
            snippets.append(f"{title} ({display}): {snippet}")
        segments.append("Organic snippets: " + " | ".join(snippets))

    # Related searches to hint follow-up questions
    related_searches = payload.get("related_searches", [])
    if related_searches:
        related = []
        for block in related_searches:
            for item in block.get("items", []):
                name = item.get("name")
                if name:
                    related.append(name)
        if related:
            segments.append("Related queries: " + ", ".join(related[:6]))

    # People Also Ask block for Q&A style info
    paa = payload.get("people_also_ask", [])
    if paa:
        questions = []
        for item in paa[:5]:
            question_text = item.get("question")
            answer_text = item.get("snippet")
            if question_text and answer_text:
                questions.append(f"{question_text}: {answer_text}")
        if questions:
            segments.append("People also ask: " + " | ".join(questions))

    if not segments:
        segments.append("No structured answer returned.")

    return "\n".join(segments)


def ask_serpapi(question: str):
    params = {
        "api_key": API_KEY,
        "engine": "google",
        "q": question,
        "num": 10,          # fetch more snippets per query
        "hl": "lt",         # prioritize Lithuanian UI language
        "gl": "lt",         # Lithuanian geo results
        "device": "desktop",
        "safe": "off",
        "filter": "0",      # do not remove similar results
        "source": "python",
        "tbs": "qdr:y"      # favor results from the last year for freshness
    }
    response = requests.get(API_URL, headers=headers, params=params, timeout=30)
    if response.status_code == 200:
        data = response.json()
        answer = summarize_serpapi_response(data)
    else:
        answer = f"Error ({response.status_code}): {response.text}"
    print("=" * 80)
    print(f"❓ Question: {question}\n")
    print("💬 Answer:")
    print(answer)
    print("=" * 80 + "\n")
    with open(OUTPUT_FILE, "a", encoding="utf-8") as file:
        file.write(f"Question: {question}\n")
        file.write(f"Answer: {answer}\n")
        file.write("=" * 80 + "\n\n")


def main():
    open(OUTPUT_FILE, "w", encoding="utf-8").close()
    for question in questions:
        ask_serpapi(question)
    print(f"✅ All results saved to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    main()

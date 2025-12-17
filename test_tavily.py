from pathlib import Path
from typing import List

import requests

API_URL = "https://api.tavily.com/search"
API_KEY = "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"
OUTPUT_PATH = Path("tavily_results.txt")
REQUEST_TIMEOUT = 30

QUESTIONS: List[str] = [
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
    "Koks sekantis uefa cempionu lygos macas sia savaite?",
]

INCLUDE_DOMAINS: List[str] = [
    "7bet.lt",
    "age.now",
    "alytausgidas.lt",
    "archyvas.zalgirioarena.lt",
    "archyvas.zalgiris.lt",
    "betshoot.lt",
    "cagewalks.com",
    "calculatorian.com",
    "casinoguru.lt",
    "casinoonline.lt",
    "fight.tickets",
    "frontkick.online",
    "fkzalgiris.lt",
    "fkkruoja.lt",
    "kaunas.kasvyksta.lt",
    "kme.lt",
    "lazybosonline.com",
    "lazybuguru.lt",
    "lkl.lt",
    "lt.johnnybet.com",
    "lt.wikipedia.org",
    "en.wikipedia.org",
    "lt.parkopedia.com",
    "ltbet.com",
    "lpt.lrv.lt",
    "maistassportui.lt",
    "mathda.com",
    "match-predictions.com",
    "nebenoriu-losti.lt",
    "purecalculators.com",
    "statymugidas.com",
    "theplayoffs.news",
    "twinsbet-lt.com",
    "ufc.news",
    "www.15min.lt",
    "www.4i.lt",
    "www.basketnews.lt",
    "www.bettingtop10.lt",
    "www.bodylogic.lt",
    "www.delfi.lt",
    "www.eurofootball.lt",
    "www.espn.com",
    "www.fightmag.com",
    "www.hipenpal.com",
    "www.imoniusteigimas.lt",
    "www.instagram.com",
    "www.itnwwe.com",
    "www.kaveikti.lt",
    "www.krepsinis.net",
    "www.krepsiniozinios.lt",
    "www.livescore.in",
    "www.livesport.com",
    "www.lrt.lt",
    "www.lrvalstybe.lt",
    "www.lrytas.lt",
    "www.ltok.lt",
    "www.ltusportas.lt",
    "www.medicina.lt",
    "www.migration.lt",
    "www.mmanews.com",
    "www.pasveik.lt",
    "www.parkme.com",
    "www.rapidtables.org",
    "www.siauliuligonine.lt",
    "www.slotsspot.com",
    "www.sportas.lt",
    "www.sportozaidynes.lt",
    "www.statymai.com",
    "www.svv.lt",
    "www.tv3.lt",
    "www.ufc.com",
    "www.ufccountdown.com",
    "www.ufcschedule.com",
    "www.zalgirioarena.lt",
    "www.zalgiris.lt",
    "yearsoldcalculator.com",
    "ziuri.lt",
]

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}


def build_payload(question: str) -> dict:
    """Create a Tavily request payload fully matching the curl reference."""
    return {
        "query": question,
        "include_answer": "advanced",
        "search_depth": "advanced",
        "max_results": 13,
        "chunks_per_source": 5,
        "include_domains": INCLUDE_DOMAINS,
    }


def ask_tavily(question: str) -> str:
    """Send a query to Tavily and return the answer or an error message."""
    payload = build_payload(question)
    try:
        response = requests.post(
            API_URL,
            headers=HEADERS,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        return f"Error contacting Tavily: {exc}"

    data = response.json()
    return data.get("answer", "No answer returned.")


def persist_result(question: str, answer: str) -> None:
    """Append the question/answer pair to the output file."""
    with OUTPUT_PATH.open("a", encoding="utf-8") as handle:
        handle.write(f"Question: {question}\n")
        handle.write(f"Answer: {answer}\n")
        handle.write("=" * 80 + "\n\n")


def main() -> None:
    OUTPUT_PATH.write_text("", encoding="utf-8")

    for question in QUESTIONS:
        answer = ask_tavily(question)
        print("=" * 80)
        print(f"❓ Question: {question}\n")
        print("💬 Answer:")
        print(answer)
        print("=" * 80 + "\n")
        persist_result(question, answer)

    print(f"✅ All results saved to '{OUTPUT_PATH}'")


if __name__ == "__main__":
    main()

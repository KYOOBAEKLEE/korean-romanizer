# Korean Romanizer: Hangul to English (Revised Romanization)

Convert Korean (Hangul, 한글) text, person names and addresses to English letters with the official **Revised Romanization of Korean** (국어의 로마자 표기법, 2000), the system used on Korean road signs, maps and government sites.

Pure Python, standard library only. Runs locally, or with no setup as a hosted API on Apify:

**[Run it on Apify Store](https://apify.com/korea-opendata/korean-romanizer)** (no install, bulk input, JSON/CSV/Excel output, REST API, Make/Zapier, MCP for AI agents)

Write-up with the rules explained: [Romanizing Korean names and addresses correctly (Silla, not Sinra)](https://dev.to/kyoo_baek_lee/romanizing-korean-names-and-addresses-correctly-silla-not-sinra-15m) on DEV.

## Why another romanizer?

Most letter-by-letter converters ignore Korean sound changes, so they produce spellings you will never see on a sign. This one applies the pronunciation rules that the official system requires.

| Korean | Letter by letter | This tool (official RR) |
|---|---|---|
| 신라 | Sinra | **Silla** |
| 종로 | Jongro | **Jongno** |
| 왕십리 | Wangsipri | **Wangsimni** |
| 독립문 | Dokripmun | **Dongnimmun** |
| 같이 | Gati | **Gachi** |
| 대관령 | Daegwanryeong | **Daegwallyeong** |

Covered rules: liaison (연음), nasalization (비음화), liquidization (유음화), ㅎ aspiration and deletion, palatalization (구개음화), cluster finals (겹받침).

### Person names, passport style

Official RR gives 김 → *Gim* and 이 → *I*, but almost nobody writes their passport that way. Name mode returns both:

| Input | Official RR | Common spelling | Passport | Other spellings |
|---|---|---|---|---|
| 김민준 | Gim Minjun | Kim Minjun | KIM MINJUN | Kim, Gim |
| 박서연 | Bak Seoyeon | Park Seoyeon | PARK SEOYEON | Park, Bak, Pak, Bahk |
| 최지우 | Choe Jiu | Choi Jiu | CHOI JIU | Choi, Choe, Choy |
| 남궁민 | Namgung Min | Namkoong Min | NAMKOONG MIN | two-syllable surname detected |

You also get a hyphenated given name (*Min-jun*) and given-name-first order (*Minjun Kim*).

### Addresses

A hyphen goes before administrative and road units (시·도·구·군·동·읍·면·로·길·대로), as the rules require:

| Input | Output |
|---|---|
| 서울특별시 종로구 세종대로 175 | Seoul-teukbyeolsi Jongno-gu Sejong-daero 175 |
| 부산광역시 해운대구 우동 | Busan-gwangyeoksi Haeundae-gu U-dong |
| 경기도 성남시 분당구 판교역로 235 | Gyeonggi-do Seongnam-si Bundang-gu Pangyoyeok-ro 235 |

## Use it in Python

`src/romanize.py` has no dependencies. Copy it into your project:

```python
from romanize import romanize_text, romanize_name

romanize_text("왕십리 독립문", capitalize="words")             # 'Wangsimni Dongnimmun'
romanize_text("서울특별시 종로구 세종대로 175", capitalize="words", address=True)
# 'Seoul-teukbyeolsi Jongno-gu Sejong-daero 175'
romanize_name("박서연")["fullNameCommon"]                      # 'Park Seoyeon'
romanize_text("신라", rules=False)                              # 'sinra' (letter by letter)
```

## Use it as an API (no code to host)

Call the hosted Actor and get the results in one request. Get a token from your [Apify console](https://console.apify.com/settings/integrations).

```bash
curl -X POST "https://api.apify.com/v2/acts/korea-opendata~korean-romanizer/run-sync-get-dataset-items?token=$APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"texts": ["김민준", "남궁민"], "mode": "name"}'
```

```python
from apify_client import ApifyClient

client = ApifyClient("YOUR_APIFY_TOKEN")
run = client.actor("korea-opendata/korean-romanizer").call(
    run_input={"texts": ["서울특별시 종로구 세종대로 175"], "mode": "address"}
)
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item["input"], "->", item["romanized"])
```

Input fields: `texts` (list of strings), `mode` (`text` | `name` | `address`), `capitalize` (`none` | `first` | `words`), `applyPronunciationRules` (`true` | `false`). Up to 100,000 lines per run. Pricing is shown on the [Store page](https://apify.com/korea-opendata/korean-romanizer); the Apify free plan's monthly credit is enough to try it.

## Tests

```bash
python3 test_romanize.py   # 50/50 examples from the official rules and common names
```

## Limits

- Without word-class information, words are treated as nouns (place and company names). Verb forms such as 막히다 are not aspirated.
- Word-specific exceptions in standard pronunciation, such as ㄴ-insertion (학여울 → *Hangnyeoul*), are not modelled.
- Passport spellings are each person's choice. Treat the common spelling as the most frequent one, not a guarantee, and check against the real passport.

Found a wrong result? Open an issue with the input and the expected spelling.

## Repository layout

- `src/romanize.py`: the romanizer (stdlib only)
- `src/main.py`, `.actor/`, `Dockerfile`: the Apify Actor wrapper
- `test_romanize.py`: self-check

## License

MIT

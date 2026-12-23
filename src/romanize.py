"""Korean Revised Romanization (국어의 로마자 표기법, 2000) with the main pronunciation rules.

Stdlib only. Covers liaison, nasalization, liquidization, ㅎ aspiration/deletion and
palatalization. Lexical exceptions (ㄴ-insertion like 학여울, tensing) are not modelled.
"""

CHO = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"]
JUNG = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i"]
# final consonant index -> jamo name; 0 = none
JONG = ["", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ", "ㄻ", "ㄼ", "ㄽ", "ㄾ", "ㄿ", "ㅀ", "ㅁ", "ㅂ", "ㅄ", "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"]
CHO_J = ["ㄱ", "ㄲ", "ㄴ", "ㄷ", "ㄸ", "ㄹ", "ㅁ", "ㅂ", "ㅃ", "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅉ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"]
CHO_R = {j: r for j, r in zip(CHO_J, CHO)}

# representative sound of a final (받침의 대표음)
REP = {"ㄱ": "ㄱ", "ㄲ": "ㄱ", "ㅋ": "ㄱ", "ㄳ": "ㄱ", "ㄺ": "ㄱ",
       "ㄴ": "ㄴ", "ㄵ": "ㄴ", "ㄶ": "ㄴ",
       "ㄷ": "ㄷ", "ㅅ": "ㄷ", "ㅆ": "ㄷ", "ㅈ": "ㄷ", "ㅊ": "ㄷ", "ㅌ": "ㄷ", "ㅎ": "ㄷ",
       "ㄹ": "ㄹ", "ㄼ": "ㄹ", "ㄽ": "ㄹ", "ㄾ": "ㄹ", "ㅀ": "ㄹ",
       "ㅁ": "ㅁ", "ㄻ": "ㅁ", "ㅂ": "ㅂ", "ㅍ": "ㅂ", "ㄿ": "ㅂ", "ㅄ": "ㅂ", "ㅇ": "ㅇ"}
FINAL_R = {"ㄱ": "k", "ㄴ": "n", "ㄷ": "t", "ㄹ": "l", "ㅁ": "m", "ㅂ": "p", "ㅇ": "ng", "": ""}
# cluster -> (stays, moves to next syllable on liaison)
SPLIT = {"ㄳ": ("ㄱ", "ㅅ"), "ㄵ": ("ㄴ", "ㅈ"), "ㄺ": ("ㄹ", "ㄱ"), "ㄻ": ("ㄹ", "ㅁ"), "ㄼ": ("ㄹ", "ㅂ"),
         "ㄽ": ("ㄹ", "ㅅ"), "ㄾ": ("ㄹ", "ㅌ"), "ㄿ": ("ㄹ", "ㅍ"), "ㅄ": ("ㅂ", "ㅅ")}
ASPIRATE = {"ㄱ": "ㅋ", "ㄷ": "ㅌ", "ㅈ": "ㅊ", "ㅂ": "ㅍ"}
NASAL = {"ㄱ": "ㅇ", "ㄷ": "ㄴ", "ㅂ": "ㅁ"}
FINAL_AS_INITIAL = {"ㄲ": "ㄲ", "ㅆ": "ㅆ"}


def is_hangul(ch):
    return "가" <= ch <= "힣"


def decompose(ch):
    c = ord(ch) - 0xAC00
    return [CHO_J[c // 588], c % 588 // 28, JONG[c % 28]]


def _apply_rules(sylls):
    """Mutate [initial, vowel_idx, final] syllables of one word into pronunciation."""
    for i in range(len(sylls) - 1):
        a, b = sylls[i], sylls[i + 1]
        f, n = a[2], b[0]
        if not f:
            continue
        # ㅎ-final rules
        if f in ("ㅎ", "ㄶ", "ㅀ"):
            base = {"ㅎ": "", "ㄶ": "ㄴ", "ㅀ": "ㄹ"}[f]
            if n in ("ㄱ", "ㄷ", "ㅈ"):
                a[2], b[0] = base, ASPIRATE[n]
                continue
            if n == "ㅇ":
                a[2] = base
                f = base
                if not f:
                    continue
            elif n == "ㅅ":
                a[2] = base
                continue
            elif n == "ㄴ":
                a[2] = "ㄴ" if f != "ㅀ" else "ㄹ"
                f = a[2]
            else:
                a[2] = base or "ㄷ"
                f = a[2]
        # liaison: final moves to the empty initial of the next syllable
        if n == "ㅇ" and f != "ㅇ":
            stay, move = SPLIT.get(f, ("", f))
            if move in ("ㄷ", "ㅌ") and b[1] == 20:  # 같이 -> 가치, 굳이 -> 구지
                move = "ㅈ" if move == "ㄷ" else "ㅊ"
            a[2], b[0] = stay, move
            continue
        if f == "ㄷ" and n == "ㅎ" and b[1] == 20:  # 굳히다 -> 구치다
            a[2], b[0] = "", "ㅊ"
            continue
        r = REP[f]
        # noun rule: ㄱ,ㄷ,ㅂ + ㅎ keep ㅎ (묵호 Mukho); RR spells it, so nothing to do
        if n == "ㄹ":
            if r == "ㄴ":
                a[2], b[0] = "ㄹ", "ㄹ"  # 신라 -> 실라
                continue
            if r in ("ㅁ", "ㅇ"):
                b[0] = "ㄴ"  # 종로 -> 종노
                continue
            if r in NASAL:
                a[2], b[0] = NASAL[r], "ㄴ"  # 독립 -> 동닙
                continue
        if r == "ㄹ" and n == "ㄴ":
            b[0] = "ㄹ"  # 별내 -> 별래
            a[2] = "ㄹ"
            continue
        if r in NASAL and n in ("ㄴ", "ㅁ"):
            a[2] = NASAL[r]  # 국민 -> 궁민
            continue
        a[2] = r


def _syll_to_roman(s, prev_final):
    ini = s[0]
    if ini == "ㄹ" and prev_final == "ㄹ":
        head = "l"
    else:
        head = CHO_R[ini]
    return head + JUNG[s[1]] + FINAL_R[REP.get(s[2], s[2])]


def romanize_word(word, rules=True):
    sylls = [decompose(ch) for ch in word]
    if rules:
        _apply_rules(sylls)
    out, prev = [], ""
    for s in sylls:
        out.append(_syll_to_roman(s, prev))
        prev = REP.get(s[2], s[2])
    return "".join(out)


# administrative units and road suffixes: hyphenated, no sound change across the hyphen (RR art. 5)
ADDRESS_SUFFIXES = ["특별자치시", "특별자치도", "특별시", "광역시", "대로", "도", "시", "군", "구", "읍", "면", "리", "동", "가", "로", "길"]


def romanize_address_word(word, rules=True):
    for suf in ADDRESS_SUFFIXES:
        if word.endswith(suf) and len(word) > len(suf):
            return romanize_word(word[: -len(suf)], rules) + "-" + romanize_word(suf, rules)
    return romanize_word(word, rules)


def romanize_text(text, rules=True, capitalize="none", address=False):
    """Romanize every Hangul run; other characters pass through unchanged."""
    res, buf = [], []
    conv = romanize_address_word if address else romanize_word

    def flush():
        if buf:
            res.append(conv("".join(buf), rules))
            buf.clear()

    for ch in text:
        if is_hangul(ch):
            buf.append(ch)
        else:
            flush()
            res.append(ch)
    flush()
    s = "".join(res)
    if capitalize == "words":
        s = " ".join(w[:1].upper() + w[1:] for w in s.split(" "))
    elif capitalize == "first":
        s = s[:1].upper() + s[1:]
    return s


# surname: (official RR, common passport spelling, other spellings seen in passports)
SURNAMES = {
    "김": ("Gim", "Kim", []), "이": ("I", "Lee", ["Yi", "Rhee", "Rhie"]), "박": ("Bak", "Park", ["Pak", "Bahk"]),
    "최": ("Choe", "Choi", ["Choy"]), "정": ("Jeong", "Jung", ["Chung", "Jeong"]), "강": ("Gang", "Kang", []),
    "조": ("Jo", "Cho", []), "윤": ("Yun", "Yoon", []), "장": ("Jang", "Jang", ["Chang"]), "임": ("Im", "Lim", ["Lim", "Yim"]),
    "한": ("Han", "Han", []), "오": ("O", "Oh", []), "서": ("Seo", "Seo", ["Suh"]), "신": ("Sin", "Shin", []),
    "권": ("Gwon", "Kwon", []), "황": ("Hwang", "Hwang", []), "안": ("An", "Ahn", []), "송": ("Song", "Song", []),
    "전": ("Jeon", "Jeon", ["Jun", "Chun"]), "홍": ("Hong", "Hong", []), "유": ("Yu", "Yoo", ["Ryu"]), "고": ("Go", "Ko", []),
    "문": ("Mun", "Moon", []), "양": ("Yang", "Yang", []), "손": ("Son", "Son", ["Sohn"]), "배": ("Bae", "Bae", ["Pae"]),
    "백": ("Baek", "Baek", ["Paik", "Paek"]), "허": ("Heo", "Heo", ["Huh", "Hur"]), "남": ("Nam", "Nam", []),
    "심": ("Sim", "Shim", []), "노": ("No", "Noh", ["Roh"]), "하": ("Ha", "Ha", []), "곽": ("Gwak", "Kwak", []),
    "성": ("Seong", "Sung", []), "차": ("Cha", "Cha", []), "주": ("Ju", "Joo", ["Chu"]), "우": ("U", "Woo", []),
    "구": ("Gu", "Koo", ["Ku"]), "민": ("Min", "Min", []), "류": ("Ryu", "Ryu", ["Yoo", "Yu"]), "나": ("Na", "Na", ["Ra"]),
    "진": ("Jin", "Jin", ["Chin"]), "지": ("Ji", "Ji", ["Chi"]), "엄": ("Eom", "Um", ["Uhm"]), "채": ("Chae", "Chae", []),
    "원": ("Won", "Won", []), "천": ("Cheon", "Cheon", ["Chun"]), "방": ("Bang", "Bang", []), "공": ("Gong", "Kong", []),
    "현": ("Hyeon", "Hyun", []), "함": ("Ham", "Ham", []), "변": ("Byeon", "Byun", []), "염": ("Yeom", "Yeom", []),
    "여": ("Yeo", "Yeo", []), "추": ("Chu", "Choo", []), "도": ("Do", "Do", []), "소": ("So", "So", []),
    "석": ("Seok", "Seok", ["Suk"]), "선": ("Seon", "Sun", []), "설": ("Seol", "Seol", ["Sul"]), "마": ("Ma", "Ma", []),
    "길": ("Gil", "Gil", ["Kil"]), "연": ("Yeon", "Yeon", ["Youn"]), "위": ("Wi", "Wi", []), "표": ("Pyo", "Pyo", []),
    "명": ("Myeong", "Myung", []), "기": ("Gi", "Ki", []), "반": ("Ban", "Ban", []), "왕": ("Wang", "Wang", []),
    "금": ("Geum", "Keum", []), "옥": ("Ok", "Ok", []), "육": ("Yuk", "Yook", []), "인": ("In", "In", []),
    "맹": ("Maeng", "Maeng", []), "제": ("Je", "Je", []), "모": ("Mo", "Mo", []), "탁": ("Tak", "Tak", []),
    "국": ("Guk", "Kook", []), "어": ("Eo", "Eo", []), "은": ("Eun", "Eun", []), "편": ("Pyeon", "Pyun", []),
    "용": ("Yong", "Yong", []), "예": ("Ye", "Ye", []), "경": ("Gyeong", "Kyung", []), "봉": ("Bong", "Bong", []),
    "사": ("Sa", "Sa", []), "부": ("Bu", "Boo", []), "목": ("Mok", "Mok", []), "형": ("Hyeong", "Hyung", []),
    "두": ("Du", "Doo", []), "감": ("Gam", "Kam", []), "음": ("Eum", "Eum", []), "동": ("Dong", "Dong", []),
    "황보": ("Hwangbo", "Hwangbo", []), "남궁": ("Namgung", "Namkoong", ["Namgoong"]), "제갈": ("Jegal", "Jegal", []),
    "선우": ("Seonu", "Sunwoo", []), "독고": ("Dokgo", "Dokgo", []), "사공": ("Sagong", "Sakong", []),
    "서문": ("Seomun", "Seomun", []), "동방": ("Dongbang", "Dongbang", []),
}
COMPOUND_3 = {"남궁", "황보", "제갈", "독고"}  # safe to split even in 3-syllable names


def split_name(name):
    name = name.replace(" ", "")
    if len(name) >= 4 and name[:2] in SURNAMES:
        return name[:2], name[2:]
    if len(name) == 3 and name[:2] in COMPOUND_3:
        return name[:2], name[2:]
    return name[:1], name[1:]


def _given(given, hyphen):
    # RR rule: sound changes inside given names are not reflected (한복남 Han Boknam)
    parts = [romanize_word(ch, rules=False) if is_hangul(ch) else ch for ch in given]
    s = "-".join(parts) if hyphen else "".join(parts)
    return s[:1].upper() + s[1:]


def romanize_name(name):
    raw = name.strip()
    if " " in raw:
        sur, given = raw.split(" ", 1)
        given = given.replace(" ", "")
    else:
        sur, given = split_name(raw)
    rr_sur, common_sur, others = SURNAMES.get(sur, (None, None, []))
    if rr_sur is None:
        rr_sur = romanize_text(sur, rules=False).capitalize()
        common_sur = rr_sur
    g = _given(given, False)
    gh = _given(given, True)
    alts = [s for s in dict.fromkeys([common_sur, rr_sur, *others])]
    return {
        "surnameKorean": sur,
        "givenNameKorean": given,
        "surnameRR": rr_sur,
        "surnameCommon": common_sur,
        "surnameAlternatives": alts,
        "givenNameRR": g,
        "givenNameHyphenated": gh,
        "fullNameRR": f"{rr_sur} {g}",
        "fullNameCommon": f"{common_sur} {g}",
        "fullNameCommonHyphenated": f"{common_sur} {gh}",
        "passportStyle": f"{common_sur.upper()} {g.upper()}",
        "westernOrder": f"{g} {common_sur}",
    }

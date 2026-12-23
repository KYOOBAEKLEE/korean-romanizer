"""Self-check against examples from the official Revised Romanization rules. Run: python3 test_romanize.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from romanize import romanize_word, romanize_text, romanize_name

WORDS = {
    # 국어의 로마자 표기법 제3장 제1항 예시 + 표준 발음
    "백마": "baengma", "종로": "jongno", "왕십리": "wangsimni", "별내": "byeollae",
    "신라": "silla", "해돋이": "haedoji", "같이": "gachi", "굳히다": "guchida", "좋고": "joko", "놓다": "nota",
    "묵호": "mukho", "집현전": "jiphyeonjeon", "구미": "gumi", "영동": "yeongdong", "백암": "baegam",
    "옥천": "okcheon", "합덕": "hapdeok", "호법": "hobeop", "월곶": "wolgot", "벚꽃": "beotkkot", "한밭": "hanbat",
    "구리": "guri", "설악": "seorak", "칠곡": "chilgok", "임실": "imsil", "울릉": "ulleung", "대관령": "daegwallyeong",
    "독립": "dongnip", "협력": "hyeomnyeok", "강릉": "gangneung", "국민": "gungmin", "한국": "hanguk",
    "안녕하세요": "annyeonghaseyo", "부산": "busan", "닭이": "dalgi", "앉아": "anja", "싫어": "sireo",
    "않고": "anko", "있어": "isseo", "밖에": "bakke", "값이": "gapsi", "의자": "uija", "압구정": "apgujeong",
}
NAMES = {
    "이규백": ("I", "Lee", "Gyubaek", "LEE GYUBAEK"),
    "한복남": ("Han", "Han", "Boknam", "HAN BOKNAM"),
    "홍빛나": ("Hong", "Hong", "Bitna", "HONG BITNA"),
    "김민준": ("Gim", "Kim", "Minjun", "KIM MINJUN"),
    "남궁민": ("Namgung", "Namkoong", "Min", "NAMKOONG MIN"),
    "선우용여": ("Seonu", "Sunwoo", "Yongyeo", "SUNWOO YONGYEO"),
    "박 서준": ("Bak", "Park", "Seojun", "PARK SEOJUN"),
}

fail = 0
for k, want in WORDS.items():
    got = romanize_word(k)
    if got != want:
        fail += 1
        print(f"FAIL word {k}: {got} != {want}")
for k, (rr, common, given, passport) in NAMES.items():
    r = romanize_name(k)
    got = (r["surnameRR"], r["surnameCommon"], r["givenNameRR"], r["passportStyle"])
    if got != (rr, common, given, passport):
        fail += 1
        print(f"FAIL name {k}: {got}")
assert romanize_text("서울특별시 종로구 123", capitalize="words") == "Seoulteukbyeolsi Jongnogu 123", romanize_text("서울특별시 종로구 123", capitalize="words")
assert romanize_text("서울특별시 종로구 세종대로 175", capitalize="words", address=True) == "Seoul-teukbyeolsi Jongno-gu Sejong-daero 175"
assert romanize_text("신문로 삼죽면 인왕리 당산동", address=True) == "sinmun-ro samjuk-myeon inwang-ri dangsan-dong"
assert romanize_name("이규백")["givenNameHyphenated"] == "Gyu-baek"
print(f"{len(WORDS) + len(NAMES) - fail}/{len(WORDS) + len(NAMES)} passed")
sys.exit(1 if fail else 0)

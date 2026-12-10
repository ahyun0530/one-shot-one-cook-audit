# scale_rules.py
# 인분을 바꿨을 때 재료량을 계산하고, 요리하기 편한 모양으로 보여 주는 규칙 모음
# 앱(백엔드)에서 그대로 가져다 쓸 수 있게 함수로 만듦

# [변수] 계산 결과를 '1/4', '1과 1/2' 같은 글자로 바꾸는 표
FRAC_TXT = {0.25: "1/4", 0.5: "1/2", 0.75: "3/4"}

# [변수] 숟가락·컵 단위를 ml로 바꾸는 표 (한국: 1컵 200ml / 영어: 1cup 240ml)
SPOON_ML = {"큰술": 15, "숟가락": 15, "스푼": 15, "작은술": 5, "컵": 200,
            "tablespoon": 15, "tablespoons": 15, "tbsp": 15, "tbs": 15, "tblsp": 15,
            "teaspoon": 5, "teaspoons": 5, "tsp": 5, "cup": 240, "cups": 240}


def frac_text(x):
    """[함수] 0.25 단위 숫자 → '1/4', '1', '1과 1/2' 같은 글자"""
    whole = int(x)  # [변수] 정수 부분
    rest = round(x - whole, 2)  # [변수] 소수 부분
    if rest == 0:  # [조건문] 딱 떨어지면 정수만
        return str(whole)
    if whole == 0:  # [조건문] 1보다 작으면 분수만
        return FRAC_TXT[rest]
    return f"{whole}과 {FRAC_TXT[rest]}"


def nice_number(x):
    """[함수] 무게 같은 숫자를 보기 좋게 (10 이상은 정수, 10 미만은 0.5 단위)"""
    if x >= 10:
        return str(int(round(x)))
    v = round(x * 2) / 2
    return str(int(v)) if v == int(v) else str(v)


def scale_spoon(value, unit, ratio):
    """[함수] 숟가락·컵 단위: 원래 단위를 유지하고, 너무 작아질 때만 더 작은 단위로 바꿈"""
    korean = unit in ("큰술", "작은술", "컵", "숟가락", "스푼")  # [변수] 한국 단위인지
    big, mid, small = ("컵", "큰술", "작은술") if korean else ("cup", "tbsp", "tsp")
    cup_ml = 200 if korean else 240
    ml = value * SPOON_ML[unit] * ratio  # [변수] 일단 ml로 바꿔서 계산
    level = 0 if SPOON_ML[unit] >= 200 else (1 if SPOON_ML[unit] == 15 else 2)  # [변수] 원래 단위 크기 (0=컵,1=큰술,2=작은술)
    if level == 0 and ml >= cup_ml / 4:  # [조건문] 원래 컵 + 1/4컵 이상 → 컵 그대로 (1/4 단위)
        return f"{frac_text(round(ml / cup_ml * 4) / 4)}{big}"
    if level <= 1 and ml >= 7.5:  # [조건문] 원래 컵·큰술 + 반 큰술 이상 → 큰술 (0.5 단위)
        return f"{nice_number(ml / 15)}{mid}"
    if ml >= 1.25:  # [조건문] 그보다 작으면 작은술 (0.5 단위)
        return f"{nice_number(ml / 5)}{small}"
    return "약간"  # 1/4 작은술보다 적으면 '약간'


def join(num, unit):
    """[함수] 숫자와 단위 붙이기 (영어 단위는 한 칸 띄움: '2 tbsp')"""
    spaced = unit.isascii() and unit.isalpha() and unit.lower() not in ("g", "kg", "ml", "l", "cm", "oz", "lb")
    return f"{num} {unit}" if spaced else f"{num}{unit}"  # [조건문] g·ml은 붙여 쓰고 tbsp 같은 영어 단어만 띄움


def scale_one(value, unit, unit_type, amount_text, base, target):
    """[함수] 재료 한 줄을 base인분 → target인분으로 바꿔서 보여 줄 글자를 돌려줌"""
    if unit_type in ("none", "unknown") or value is None:  # [조건문] '약간' 등은 그대로
        return str(amount_text) if amount_text == amount_text else ""
    ratio = target / base  # [변수] 몇 배로 바꿀지 (예: 4인분→1인분 = 0.25)
    v = value * ratio  # [변수] 그냥 비례한 값
    if unit_type == "package_serving":  # [조건문] 카레·짜장 가루 등: 인분으로 표시 + g 참고
        return f"{target}인분 분량 (포장 표기대로, 약 {nice_number(v)}{unit})"
    if unit_type == "weight":  # [조건문] g·ml 등: 정확히
        return join(nice_number(v), unit)
    if unit_type == "spoon":
        out = scale_spoon(value, unit, ratio)
        return out if out == "약간" or not out[-1].isascii() else out.replace("tbsp", " tbsp").replace("tsp", " tsp").replace("cup", " cup")
    if unit_type == "count":  # [조건문] 개·모·마리: 1/4 단위 반올림, 최소 1/4
        return join(frac_text(max(0.25, round(v * 4) / 4)), unit)
    if unit_type == "small_count":  # [조건문] 장·쪽·알: 정수, 최소 1
        return join(max(1, round(v)), unit)
    return str(amount_text)

import requests
import zipfile
import io
import re
import xml.etree.ElementTree as ET
import pandas as pd

DART_BASE = "https://opendart.fss.or.kr/api"

# ── 계정과목 매핑 (DART XML account_nm → 내부 레이블) ──
ACCOUNT_NAME_MAP = {
    # 재무상태표
    "유동자산": "유동자산",
    "당좌자산": "당좌자산",
    "현금및현금성자산": "현금및현금성자산",
    "현금 및 현금성자산": "현금및현금성자산",
    "매출채권": "매출채권",
    "재고자산": "재고자산",
    "비유동자산": "비유동자산",
    "유동부채": "유동부채",
    "비유동부채": "비유동부채",
    "자본금": "자본금",
    # 자산총계 / 부채총계 / 자본총계
    "자산총계": "자산",
    "부채총계": "부채",
    "자본총계": "자본",
    # 손익계산서
    "매출액": "매출액",
    "매출원가": "매출원가",
    "매출총이익": "매출이익",
    "매출이익": "매출이익",
    "판매비와관리비": "판매비와관리비",
    "판매비와일반관리비": "판매비와관리비",
    "영업이익": "영업이익",
    "영업이익(손실)": "영업이익",
    "법인세비용차감전순이익": "세전이익",
    "법인세차감전순이익(손실)": "세전이익",
    "법인세비용차감전이익(손실)": "세전이익",
    "세전이익": "세전이익",
    "당기순이익": "당기순이익",
    "당기순이익(손실)": "당기순이익",
}

# ── DART 표준 계정코드 매핑 (account_nm 매칭 실패 시 fallback) ──
ACODE_MAP = {
    "11200000040000": "유동자산",
    "11130000030000": "당좌자산",
    "11110000040000": "현금및현금성자산",
    "11115000010000": "매출채권",
    "11140000040000": "재고자산",
    "11400000050000": "비유동자산",
    "11000000010000": "자산",   # 자산총계
    "11600000050000": "부채",   # 부채총계
    "11510000040000": "유동부채",
    "11700000040000": "비유동부채",
    "11800000060000": "자본",   # 자본총계
    "11810000010000": "자본금",
    "12100000010000": "매출액",
    "12200000010000": "매출이익",  # 매출총이익
    "12300000010000": "판매비와관리비",
    "12500000010000": "영업이익",
    "12600000010000": "세전이익",
    "12700000020000": "당기순이익",
}

BS_ITEMS = ["자산", "유동자산", "당좌자산", "현금및현금성자산", "매출채권", "재고자산",
            "비유동자산", "부채", "유동부채", "비유동부채", "자본", "자본금"]

IS_ITEMS = ["매출액", "매출원가", "매출이익", "판매비와관리비", "영업이익", "세전이익", "당기순이익"]


# ────────────────────────────────────────────────
# Corp Code 검색
# ────────────────────────────────────────────────
def fetch_corp_codes(api_key: str) -> pd.DataFrame:
    url = f"{DART_BASE}/corpCode.xml?crtfc_key={api_key}"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(resp.content)) as z:
        with z.open("CORPCODE.xml") as f:
            content = f.read().decode("utf-8")
    root = ET.fromstring(content)
    rows = []
    for item in root.findall("list"):
        rows.append({
            "corp_code": item.findtext("corp_code", ""),
            "corp_name": item.findtext("corp_name", ""),
            "stock_code": item.findtext("stock_code", ""),
            "modify_date": item.findtext("modify_date", ""),
        })
    return pd.DataFrame(rows)


def search_corp(api_key: str, company_name: str) -> pd.DataFrame:
    df = fetch_corp_codes(api_key)
    return df[df["corp_name"].str.contains(company_name, na=False)].reset_index(drop=True)


# ────────────────────────────────────────────────
# 사업보고서 재무제표 (상장사 / 대형 비상장사)
# ────────────────────────────────────────────────
def _fetch_business_report(api_key: str, corp_code: str, year: str, report_code: str) -> dict:
    result = {}
    for fs_div in ["OFS", "CFS"]:
        url = (f"{DART_BASE}/fnlttSinglAcnt.json"
               f"?crtfc_key={api_key}&corp_code={corp_code}"
               f"&bsns_year={year}&reprt_code={report_code}&fs_div={fs_div}")
        try:
            resp = requests.get(url, timeout=30)
            data = resp.json()
            if data.get("status") == "000" and data.get("list"):
                for item in data["list"]:
                    acct_nm = item.get("account_nm", "").strip()
                    label = ACCOUNT_NAME_MAP.get(acct_nm)
                    if not label or label in result:
                        continue
                    raw = item.get("thstrm_amount", "0") or "0"
                    try:
                        val = int(raw.replace(",", ""))
                    except ValueError:
                        val = 0
                    result[label] = round(val / 1_000_000, 0)  # 원 → 백만원
                return result  # OFS 성공하면 CFS 불필요
        except Exception:
            pass
    return result


# ────────────────────────────────────────────────
# 감사보고서 XML 파서 (비상장 소규모 법인)
# ────────────────────────────────────────────────
def _parse_dart_xml(xml_content: str) -> dict:
    """DART 감사보고서 XML에서 재무 수치 추출"""
    result = {}

    # 각 TR 블록 파싱: TE ADELIM=0(계정명), ADELIM=1(개별값), ADELIM=2(합계)
    tr_pattern = re.compile(r'<TR[^>]*>(.*?)</TR>', re.DOTALL)
    te_pattern = re.compile(r'<TE[^>]*ADELIM="(\d)"[^>]*(?:ACODE="([^"]*)")?[^>]*>(.*?)</TE>', re.DOTALL)

    for tr_match in tr_pattern.finditer(xml_content):
        tr_content = tr_match.group(1)
        te_cells = {}
        for te_match in te_pattern.finditer(tr_content):
            adelim = te_match.group(1)
            acode = te_match.group(2) or ""
            text = re.sub(r'<[^>]+>', '', te_match.group(3)).strip()
            te_cells[adelim] = {"text": text, "acode": acode}

        if "0" not in te_cells:
            continue

        acct_nm = te_cells["0"]["text"]
        acode = te_cells["0"]["acode"]

        # 값 결정: ADELIM=2(그룹합계) 우선, 없으면 ADELIM=1(개별값)
        raw_val = ""
        for d in ["2", "1"]:
            if d in te_cells and te_cells[d]["text"]:
                raw_val = te_cells[d]["text"]
                break

        if not raw_val:
            continue

        # 레이블 결정: account_nm 매칭 (긴 키 우선) → ACODE fallback
        label = None
        clean_nm = acct_nm.replace(" ", "").replace("\xa0", "").replace(".", "")
        # 긴 키워드부터 매칭해야 "유동자산"이 "비유동자산"을 오염시키지 않음
        sorted_keys = sorted(ACCOUNT_NAME_MAP.keys(), key=len, reverse=True)
        for k in sorted_keys:
            kc = k.replace(" ", "")
            if kc in clean_nm or clean_nm.endswith(kc):
                label = ACCOUNT_NAME_MAP[k]
                break
        if not label:
            label = ACODE_MAP.get(acode)

        if not label or label in result:
            continue

        # 숫자 파싱 (음수 처리: 괄호 표기)
        is_neg = raw_val.startswith("(") or raw_val.startswith("-")
        clean_num = re.sub(r'[^\d]', '', raw_val)
        if not clean_num:
            continue
        try:
            val = int(clean_num)
            if is_neg:
                val = -val
        except ValueError:
            continue

        # 감사보고서 XML은 항상 원 단위 → 백만원으로 변환
        val = round(val / 1_000_000, 1)

        result[label] = val

    return result


def _fetch_audit_report(api_key: str, corp_code: str, year: str) -> dict:
    """감사보고서에서 재무데이터 추출"""
    # 1. 해당 연도 감사보고서 목록 조회
    start_dt = f"{year}0101"
    end_dt = f"{int(year)+1}1231"
    list_url = (f"{DART_BASE}/list.json?crtfc_key={api_key}&corp_code={corp_code}"
                f"&bgn_de={start_dt}&end_de={end_dt}&page_count=10")
    try:
        resp = requests.get(list_url, timeout=30)
        filings = resp.json().get("list", [])
    except Exception:
        return {}

    # 해당 연도 결산월 감사보고서 찾기
    target_keyword = f"({year}.12)"
    rcept_no = None
    for f in filings:
        nm = f.get("report_nm", "")
        if "감사보고서" in nm and target_keyword in nm and "기재정정" not in nm:
            rcept_no = f.get("rcept_no")
            break
    # 못 찾으면 첫 번째 감사보고서 사용
    if not rcept_no:
        for f in filings:
            if "감사보고서" in f.get("report_nm", ""):
                rcept_no = f.get("rcept_no")
                break

    if not rcept_no:
        return {}

    # 2. 문서 다운로드 및 파싱
    doc_url = f"{DART_BASE}/document.xml?crtfc_key={api_key}&rcept_no={rcept_no}"
    try:
        doc_resp = requests.get(doc_url, timeout=60)
        with zipfile.ZipFile(io.BytesIO(doc_resp.content)) as z:
            xml_files = [n for n in z.namelist() if n.endswith(".xml")]
            if not xml_files:
                return {}
            with z.open(xml_files[0]) as xf:
                xml_content = xf.read().decode("utf-8", errors="replace")
    except Exception:
        return {}

    return _parse_dart_xml(xml_content)


# ────────────────────────────────────────────────
# 통합 진입점
# ────────────────────────────────────────────────
def build_company_summary(api_key: str, corp_code: str, company_name: str,
                          year: str, report_code: str = "11011") -> dict:
    # 1. 사업보고서 API 시도 (상장사)
    data = _fetch_business_report(api_key, corp_code, year, report_code)

    # 2. 실패 시 감사보고서 XML 파싱 (비상장사)
    if not data:
        data = _fetch_audit_report(api_key, corp_code, year)

    data["회사명"] = company_name
    data["연도"] = year

    # 비율 계산
    equity = data.get("자본", 0) or 0
    liabilities = data.get("부채", 0) or 0
    current_assets = data.get("유동자산", 0) or 0
    current_liabilities = data.get("유동부채", 0) or 0
    revenue = data.get("매출액", 0) or 0

    data["부채비율"] = round(liabilities / equity * 100, 1) if equity else None
    data["자기자본비율"] = round(equity / (equity + liabilities) * 100, 1) if (equity + liabilities) else None
    data["유동비율"] = round(current_assets / current_liabilities * 100, 1) if current_liabilities else None
    data["매출이익률"] = round((data.get("매출이익", 0) or 0) / revenue * 100, 1) if revenue else None
    data["영업이익률"] = round((data.get("영업이익", 0) or 0) / revenue * 100, 1) if revenue else None
    data["순이익률"] = round((data.get("당기순이익", 0) or 0) / revenue * 100, 1) if revenue else None

    return data

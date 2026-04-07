import streamlit as st
from snowflake.snowpark.context import get_active_session
from concurrent.futures import ThreadPoolExecutor, as_completed
import math
import time

session = get_active_session()

st.set_page_config(page_title="상권 분석 QA 테스트", page_icon="🧪", layout="wide")
st.title("🧪 상권 분석 서비스 — 데이터 품질 QA 테스트")
st.caption("범위 검증 · 논리 정합성 · 중복 조인 감지 · 병렬 처리 신뢰성 · 시각화 대시보드")

# ───────────────────────────────────────────────
# 테스트 유틸 함수
# ───────────────────────────────────────────────
results_log = []  # 시각화용 결과 누적

def pass_fail(condition, label, detail=""):
    status = "PASS" if condition else "FAIL"
    results_log.append({"label": label, "status": status})
    if condition:
        st.success(f"✅ PASS | {label}" + (f" — {detail}" if detail else ""))
    else:
        st.error(f"❌ FAIL | {label}" + (f" — {detail}" if detail else ""))
    return condition

def warn_check(condition, label, detail=""):
    status = "PASS" if condition else "WARN"
    results_log.append({"label": label, "status": status})
    if condition:
        st.success(f"✅ PASS | {label}" + (f" — {detail}" if detail else ""))
    else:
        st.warning(f"⚠️ WARN | {label}" + (f" — {detail}" if detail else ""))
    return condition

# ───────────────────────────────────────────────
# 테스트 동네 선택
# ───────────────────────────────────────────────
DISTRICT_MAP = {
    "서초구": ["반포동", "서초동", "방배동", "양재동", "잠원동"],
    "영등포구": ["여의도동", "신길동", "당산동", "영등포동"],
    "중구": ["명동1가", "신당동", "을지로1가", "황학동"]
}

st.markdown("### 테스트 대상 동네 선택")
col1, col2 = st.columns(2)
with col1:
    gu_select = st.selectbox("구 선택", list(DISTRICT_MAP.keys()))
with col2:
    dong_select = st.selectbox("동 선택", DISTRICT_MAP[gu_select])

if st.button("🧪 전체 테스트 실행"):
    results_log.clear()
    total_pass = total_fail = total_warn = 0

    # ════════════════════════════════════════════
    # TEST 1: 소득/자산 데이터 범위 및 논리 검증
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 1: 소득/자산 데이터")
    st.caption("소득·직업군 비율이 현실적 범위 내에 있는지, 중복 조인으로 행이 뻥튀기되지 않았는지 검증합니다")

    query_asset = f"""
    WITH T_REGION AS (
        SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE
        FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
        WHERE SGG = '{gu_select}' 
        AND EMD = '{dong_select}'
    )
    SELECT 
        AVG(A.AVERAGE_INCOME / 10000) AS AVG_INCOME_EOKWON, 
        AVG(A.RATE_HIGHEND) AS RATE_HIGHEND,
        AVG(A.RATE_MODEL_GROUP_LARGE_COMPANY_EMPLOYEE) AS RATE_LARGE_CO,
        AVG(A.RATE_MODEL_GROUP_PROFESSIONAL_EMPLOYEE) AS RATE_PROFESSIONAL,
        AVG(A.RATE_MODEL_GROUP_EXECUTIVES) AS RATE_EXECUTIVES,
        AVG(A.RATE_MODEL_GROUP_GENERAL_SELF_EMPLOYED) AS RATE_SELF_EMPLOYED
    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO A
    JOIN T_REGION R 
        ON LEFT(A.DISTRICT_CODE, 8) = R.REGION_CODE
    WHERE A.STANDARD_YEAR_MONTH >= '202401'
    GROUP BY A.STANDARD_YEAR_MONTH
    """
    try:
        df_asset = session.sql(query_asset).to_pandas()

        r = pass_fail(len(df_asset) < 1000, "중복 조인 행 수 감시 (1,000행 미만)", f"반환 행: {len(df_asset):,}행")
        total_pass += r; total_fail += not r

        if not df_asset.empty:
            avg_income = df_asset['AVG_INCOME_EOKWON'].mean()
            avg_highend = df_asset['RATE_HIGHEND'].mean()

            r = pass_fail(0.1 <= avg_income <= 100, "평균 소득 현실 범위 (0.1~100억)", f"실제: {round(avg_income,2)}억원")
            total_pass += r; total_fail += not r

            r = pass_fail(0 <= avg_highend <= 100, "고소득 비율 범위 (0~100%)", f"실제: {round(avg_highend,1)}%")
            total_pass += r; total_fail += not r

            job_cols = ['RATE_LARGE_CO','RATE_PROFESSIONAL','RATE_EXECUTIVES','RATE_SELF_EMPLOYED']
            job_sum = df_asset[job_cols].mean().sum()
            r = warn_check(job_sum <= 100, "직업군 비율 합산 ≤ 100%", f"합계: {round(job_sum,1)}%")
            total_pass += r; total_warn += not r

    except Exception as e:
        st.error(f"❌ FAIL | TEST 1 쿼리 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 2: 카드소비 데이터 — 중복 조인 + diff 균형 검증
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 2: 카드소비 데이터 논리 정합성")
    st.caption("diff 합산이 0에 수렴해야 하는 이유: 전체 평균 대비 차이값이므로 양수·음수가 균형을 이뤄야 함")

    query_card_raw = f"""
    WITH T_REGION AS (
        SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE
        FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
        WHERE SGG = '{gu_select}' AND EMD = '{dong_select}'
    )
    SELECT 
        C.STANDARD_YEAR_MONTH,
        AVG(C.FOOD_SALES) AS FOOD_SALES, 
        AVG(C.COFFEE_SALES) AS COFFEE_SALES, 
        AVG(C.BEAUTY_SALES) AS BEAUTY_SALES,
        AVG(C.CLOTHING_ACCESSORIES_SALES) AS CLOTHING_ACCESSORIES_SALES, 
        AVG(C.ENTERTAINMENT_SALES) AS ENTERTAINMENT_SALES,
        AVG(C.EDUCATION_ACADEMY_SALES) AS EDUCATION_ACADEMY_SALES, 
        AVG(C.MEDICAL_SALES) AS MEDICAL_SALES, 
        AVG(C.TOTAL_SALES) AS TOTAL_SALES
    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C
    JOIN T_REGION R 
        ON LEFT(C.DISTRICT_CODE, 8) = R.REGION_CODE
    WHERE C.STANDARD_YEAR_MONTH >= '202401'
    GROUP BY C.STANDARD_YEAR_MONTH
    """

    query_card_avg = """
    SELECT AVG(FOOD_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_FOOD,
           AVG(COFFEE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_COFFEE,
           AVG(BEAUTY_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_BEAUTY,
           AVG(CLOTHING_ACCESSORIES_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_CLOTHING,
           AVG(ENTERTAINMENT_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_ENTERTAINMENT,
           AVG(EDUCATION_ACADEMY_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_EDUCATION,
           AVG(MEDICAL_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_MEDICAL
    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO
    WHERE STANDARD_YEAR_MONTH>='202401'
    """

    try:
        df_card_raw = session.sql(query_card_raw).to_pandas()
        df_card_avg = session.sql(query_card_avg).to_pandas()

        r = pass_fail(len(df_card_raw) < 500, "카드소비 중복 조인 감시 (500행 미만)", f"반환 행: {len(df_card_raw):,}행")
        total_pass += r; total_fail += not r

        if not df_card_raw.empty and not df_card_avg.empty:
            avg_row = df_card_avg.iloc[0]
            total_sales_mean = df_card_raw['TOTAL_SALES'].mean()

            categories = {
                'FOOD_SALES': 'AVG_RATIO_FOOD',
                'COFFEE_SALES': 'AVG_RATIO_COFFEE',
                'BEAUTY_SALES': 'AVG_RATIO_BEAUTY',
                'CLOTHING_ACCESSORIES_SALES': 'AVG_RATIO_CLOTHING',
                'ENTERTAINMENT_SALES': 'AVG_RATIO_ENTERTAINMENT',
                'EDUCATION_ACADEMY_SALES': 'AVG_RATIO_EDUCATION',
                'MEDICAL_SALES': 'AVG_RATIO_MEDICAL',
            }

            diff_values = []
            for cat_col, avg_col in categories.items():
                dong_ratio = df_card_raw[cat_col].mean() / total_sales_mean * 100 if total_sales_mean > 0 else 0
                avg_ratio = avg_row[avg_col] if avg_row[avg_col] else 0
                diff_values.append(round(dong_ratio - avg_ratio, 2))

            diff_sum = sum(diff_values)
            pos_count = sum(1 for d in diff_values if d > 0)
            neg_count = sum(1 for d in diff_values if d < 0)

            r = warn_check(abs(diff_sum) < 20, "diff 합산 균형 검증 (절댓값 20 미만)", f"합산: {round(diff_sum,2)}")
            total_pass += r; total_warn += not r

            r = warn_check(pos_count > 0 and neg_count > 0, "양수·음수 업종 모두 존재", f"양수: {pos_count}개, 음수: {neg_count}개")
            total_pass += r; total_warn += not r

            r = pass_fail(total_sales_mean > 0, "총 소비액 양수", f"평균: {int(total_sales_mean):,}원")
            total_pass += r; total_fail += not r

    except Exception as e:
        st.error(f"❌ FAIL | TEST 2 쿼리 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 3: 인구 구성 논리 정합성
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 3: 인구 구성 데이터")
    st.caption("연령대 합계가 전체 인구를 초과하지 않는지, 각 비율이 0~100% 내에 있는지 논리 정합성을 검증합니다")

    query_pop = f"""
    SELECT TOTAL, AGE_20S, AGE_30S, AGE_40S, AGE_50S, AGE_60S,
           YYYYMMDD
    FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
    WHERE SGG='{gu_select}' AND EMD='{dong_select}'
    ORDER BY YYYYMMDD DESC LIMIT 1
    """
    try:
        df_pop = session.sql(query_pop).to_pandas()
        r = pass_fail(not df_pop.empty, "데이터 존재 여부")
        total_pass += r; total_fail += not r

        if not df_pop.empty:
            row = df_pop.iloc[0]
            total_pop = row['TOTAL'] or 0
            age_sum = sum([max(float(row[c] or 0), 0) for c in ['AGE_20S','AGE_30S','AGE_40S','AGE_50S','AGE_60S']])

            r = pass_fail(total_pop > 0, "거주 인구 > 0", f"{int(total_pop):,}명")
            total_pass += r; total_fail += not r

            r = pass_fail(age_sum <= total_pop * 1.05, "인구 논리 정합성 (연령대 합 ≤ 전체 인구)", f"연령대 합: {int(age_sum):,} / 전체: {int(total_pop):,}")
            total_pass += r; total_fail += not r

            invalid = []
            for col in ['AGE_20S','AGE_30S','AGE_40S','AGE_50S']:
                val = row[col] or 0
                ratio = val / total_pop * 100 if total_pop > 0 else 0
                if not (0 <= ratio <= 100):
                    invalid.append(f"{col}={round(ratio,1)}%")
            r = pass_fail(len(invalid) == 0, "각 연령대 비율 0~100%", f"이상: {invalid}" if invalid else "모두 정상")
            total_pass += r; total_fail += not r

    except Exception as e:
        st.error(f"❌ FAIL | TEST 3 쿼리 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 4: 유동인구
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 4: 유동인구 데이터")
    st.caption("방문인구가 음수이거나 비현실적으로 큰 값(100만 이상)이면 데이터 오염으로 판단합니다")

    query_float = f"""
    SELECT AVG(VISITING_POPULATION) AS AVG_VISITING
    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F
    JOIN KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
        ON LEFT(F.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
    WHERE P.SGG='{gu_select}' AND P.EMD='{dong_select}' AND F.STANDARD_YEAR_MONTH>='202401'
    """
    try:
        df_float = session.sql(query_float).to_pandas()
        r = pass_fail(not df_float.empty, "데이터 존재 여부")
        total_pass += r; total_fail += not r

        if not df_float.empty:
            visiting = df_float.iloc[0]['AVG_VISITING']
            r = pass_fail(visiting is not None and not math.isnan(float(visiting)) and visiting >= 0, "방문인구 음수 아님", f"{int(visiting):,}명")
            total_pass += r; total_fail += not r
            r = warn_check(visiting < 1_000_000, "방문인구 비현실적 값 감지 (100만 미만)", f"{int(visiting):,}명")
            total_pass += r; total_warn += not r

    except Exception as e:
        st.error(f"❌ FAIL | TEST 4 쿼리 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 5: 상권 종합 점수
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 5: 상권 종합 점수")
    st.caption("정규화 점수가 0~100 범위를 벗어나거나 순위가 전체 동네 수를 초과하면 점수 산출 로직 오류입니다")

    query_score = f"""
    WITH T_ALL AS (
        SELECT LEFT(P.BJD_CODE,8) AS REGION_CODE, P.SGG||' '||P.EMD AS REGION,
               AVG(F.VISITING_POPULATION) AS AVG_VISITING, AVG(C.TOTAL_SALES) AS AVG_TOTAL_SALES,
               AVG(A.RATE_HIGHEND) AS RATE_HIGHEND,
               AVG((P.AGE_20S+P.AGE_30S)/NULLIF(P.TOTAL,0)*100) AS YOUNG_RATIO
        FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
        JOIN SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F ON LEFT(P.BJD_CODE,8)=LEFT(F.DISTRICT_CODE,8)
        JOIN SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C ON LEFT(P.BJD_CODE,8)=LEFT(C.DISTRICT_CODE,8)
        JOIN SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO A ON LEFT(P.BJD_CODE,8)=LEFT(A.DISTRICT_CODE,8)
        WHERE F.STANDARD_YEAR_MONTH>='202401' AND C.STANDARD_YEAR_MONTH>='202401' AND A.STANDARD_YEAR_MONTH>='202401'
        GROUP BY LEFT(P.BJD_CODE,8), P.SGG||' '||P.EMD HAVING AVG(F.VISITING_POPULATION)>=100
    ),
    T_MAX AS (SELECT MAX(AVG_VISITING) AS MAX_V, MAX(AVG_TOTAL_SALES) AS MAX_S, MAX(RATE_HIGHEND) AS MAX_H, MAX(YOUNG_RATIO) AS MAX_Y FROM T_ALL),
    T_SCORE AS (
        SELECT T_ALL.*, ROUND((AVG_VISITING/NULLIF(M.MAX_V,0))*30+(AVG_TOTAL_SALES/NULLIF(M.MAX_S,0))*30+(RATE_HIGHEND/NULLIF(M.MAX_H,0))*20+(YOUNG_RATIO/NULLIF(M.MAX_Y,0))*20,2) AS TOTAL_SCORE
        FROM T_ALL, T_MAX M
    ),
    T_RANKED AS (SELECT *, RANK() OVER (ORDER BY TOTAL_SCORE DESC) AS SCORE_RANK, COUNT(*) OVER() AS TOTAL_COUNT FROM T_SCORE)
    SELECT TOTAL_SCORE, SCORE_RANK, TOTAL_COUNT FROM T_RANKED WHERE REGION='{gu_select} {dong_select}'
    """
    try:
        df_score = session.sql(query_score).to_pandas()
        r = warn_check(not df_score.empty, "상권 점수 데이터 존재 (방문인구 100명 이상)", "방문인구 100명 미만이면 정상 제외")
        total_pass += r; total_warn += not r

        if not df_score.empty:
            score = df_score.iloc[0]['TOTAL_SCORE']
            rank = df_score.iloc[0]['SCORE_RANK']
            count = df_score.iloc[0]['TOTAL_COUNT']
            r = pass_fail(0 <= score <= 100, "상권 점수 범위 (0~100점)", f"{score}점")
            total_pass += r; total_fail += not r
            r = pass_fail(1 <= rank <= count, "순위 유효성", f"{rank}위 / {count}개 동네")
            total_pass += r; total_fail += not r

    except Exception as e:
        st.error(f"❌ FAIL | TEST 5 쿼리 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 6: 아파트 시세 논리 정합성
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 6: 아파트 시세 데이터")
    st.caption("매매가가 전세가보다 낮으면 역전세 데이터 오류입니다. 평당 500만원 미만이면 단위 사고를 의심합니다")

    query_apt = f"""
    SELECT MEME_PRICE_PER_SUPPLY_PYEONG, JEONSE_PRICE_PER_SUPPLY_PYEONG
    FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_APT_RICHGO_MARKET_PRICE_M_H
    WHERE SGG='{gu_select}' AND EMD='{dong_select}' AND YYYYMMDD>='2024-01-01'
    ORDER BY YYYYMMDD DESC LIMIT 1
    """
    try:
        df_apt = session.sql(query_apt).to_pandas()
        r = warn_check(not df_apt.empty, "데이터 존재 여부", "아파트 없는 지역은 정상 제외")
        total_pass += r; total_warn += not r

        if not df_apt.empty:
            row = df_apt.iloc[0]
            meme = row['MEME_PRICE_PER_SUPPLY_PYEONG']
            jeonse = row['JEONSE_PRICE_PER_SUPPLY_PYEONG']
            has_meme = meme is not None and not math.isnan(float(meme))
            has_jeonse = jeonse is not None and not math.isnan(float(jeonse))

            if has_meme:
                r = pass_fail(meme > 0, "평당 매매가 양수", f"{meme:,.0f}만원")
                total_pass += r; total_fail += not r
                r = warn_check(meme > 500, "매매가 단위 현실성 (500만원↑)", f"{meme:,.0f}만원")
                total_pass += r; total_warn += not r
                if has_jeonse:
                    r = pass_fail(meme >= jeonse, "매매가 ≥ 전세가 (역전세 오류 감지)", f"매매: {meme:,.0f} / 전세: {jeonse:,.0f}만원")
                    total_pass += r; total_fail += not r
            else:
                st.info("ℹ️ 아파트 시세 없음 — 서비스에서 정상 처리됨")

    except Exception as e:
        st.error(f"❌ FAIL | TEST 6 쿼리 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 7: 순차 vs 병렬 실행 성능 및 결과 일관성 검증
    # 실제 서비스에서 사용하는 6개 쿼리를 기준으로 비교
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 7: 순차 vs 병렬 실행 — 성능 및 결과 일관성 검증")
    st.caption("실제 서비스의 6개 쿼리를 순차/병렬로 실행해 결과 동일성과 속도 향상 여부를 검증합니다")

    # 실제 서비스에서 사용하는 6개 쿼리 정의
    service_queries = {
        "소득/자산": f"""
            SELECT AVG(AVERAGE_INCOME)/10000 AS AVG_INCOME_EOKWON, AVG(RATE_HIGHEND) AS RATE_HIGHEND,
                   AVG(AVERAGE_SCORE) AS AVG_CREDIT_SCORE,
                   AVG(RATE_MODEL_GROUP_LARGE_COMPANY_EMPLOYEE) AS RATE_LARGE_CO,
                   AVG(RATE_MODEL_GROUP_PROFESSIONAL_EMPLOYEE) AS RATE_PROFESSIONAL,
                   AVG(RATE_MODEL_GROUP_EXECUTIVES) AS RATE_EXECUTIVES,
                   AVG(RATE_MODEL_GROUP_GENERAL_SELF_EMPLOYED) AS RATE_SELF_EMPLOYED
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO A
            JOIN KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
                ON LEFT(A.DISTRICT_CODE,8) = LEFT(P.BJD_CODE,8)
            WHERE P.SGG='{gu_select}' AND P.EMD='{dong_select}' AND A.STANDARD_YEAR_MONTH>='202401'
        """,
        "카드소비": f"""
            WITH T_DONG AS (
                SELECT AVG(TOTAL_SALES) AS AVG_TOTAL_SALES,
                       AVG(FOOD_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_FOOD,
                       AVG(COFFEE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_COFFEE,
                       AVG(BEAUTY_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_BEAUTY,
                       AVG(CLOTHING_ACCESSORIES_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_CLOTHING,
                       AVG(ENTERTAINMENT_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_ENTERTAINMENT,
                       AVG(EDUCATION_ACADEMY_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_EDUCATION,
                       AVG(MEDICAL_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_MEDICAL,
                       AVG(SPORTS_CULTURE_LEISURE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_SPORTS,
                       AVG(DEPARTMENT_STORE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS RATIO_DEPT
                FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C
                JOIN KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
                    ON LEFT(C.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
                WHERE P.SGG='{gu_select}' AND P.EMD='{dong_select}' AND C.STANDARD_YEAR_MONTH>='202401'
            ),
            T_AVG AS (
                SELECT AVG(FOOD_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_FOOD,
                       AVG(COFFEE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_COFFEE,
                       AVG(BEAUTY_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_BEAUTY,
                       AVG(CLOTHING_ACCESSORIES_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_CLOTHING,
                       AVG(ENTERTAINMENT_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_ENTERTAINMENT,
                       AVG(EDUCATION_ACADEMY_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_EDUCATION,
                       AVG(MEDICAL_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_MEDICAL,
                       AVG(SPORTS_CULTURE_LEISURE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_SPORTS,
                       AVG(DEPARTMENT_STORE_SALES)/NULLIF(AVG(TOTAL_SALES),0)*100 AS AVG_RATIO_DEPT
                FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO
                WHERE STANDARD_YEAR_MONTH>='202401'
            )
            SELECT D.AVG_TOTAL_SALES,
                   ROUND(D.RATIO_FOOD-A.AVG_RATIO_FOOD,1) AS DIFF_FOOD,
                   ROUND(D.RATIO_COFFEE-A.AVG_RATIO_COFFEE,1) AS DIFF_COFFEE,
                   ROUND(D.RATIO_BEAUTY-A.AVG_RATIO_BEAUTY,1) AS DIFF_BEAUTY,
                   ROUND(D.RATIO_CLOTHING-A.AVG_RATIO_CLOTHING,1) AS DIFF_CLOTHING,
                   ROUND(D.RATIO_ENTERTAINMENT-A.AVG_RATIO_ENTERTAINMENT,1) AS DIFF_ENTERTAINMENT,
                   ROUND(D.RATIO_EDUCATION-A.AVG_RATIO_EDUCATION,1) AS DIFF_EDUCATION,
                   ROUND(D.RATIO_MEDICAL-A.AVG_RATIO_MEDICAL,1) AS DIFF_MEDICAL,
                   ROUND(D.RATIO_SPORTS-A.AVG_RATIO_SPORTS,1) AS DIFF_SPORTS,
                   ROUND(D.RATIO_DEPT-A.AVG_RATIO_DEPT,1) AS DIFF_DEPT
            FROM T_DONG D, T_AVG A
        """,
        "인구구성": f"""
            SELECT AVG(TOTAL) AS AVG_TOTAL, AVG(AGE_20S) AS AVG_20S, AVG(AGE_30S) AS AVG_30S,
                   AVG(AGE_40S) AS AVG_40S, AVG(AGE_50S) AS AVG_50S,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN AGE_20S+AGE_30S ELSE NULL END) AS RECENT_YOUNG,
                   AVG(CASE WHEN YYYYMMDD<'2024-01-01' THEN AGE_20S+AGE_30S ELSE NULL END) AS PAST_YOUNG
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
            WHERE SGG='{gu_select}' AND EMD='{dong_select}'
        """,
        "아파트시세": f"""
            SELECT AVG(MEME_PRICE_PER_SUPPLY_PYEONG) AS AVG_MEME_PRICE,
                   AVG(JEONSE_PRICE_PER_SUPPLY_PYEONG) AS AVG_JEONSE_PRICE
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_APT_RICHGO_MARKET_PRICE_M_H
            WHERE SGG='{gu_select}' AND EMD='{dong_select}' AND YYYYMMDD>='2024-01-01'
        """,
        "유동인구": f"""
            SELECT AVG(VISITING_POPULATION) AS AVG_VISITING,
                   AVG(RESIDENTIAL_POPULATION) AS AVG_RESIDENTIAL,
                   AVG(WORKING_POPULATION) AS AVG_WORKING
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F
            JOIN KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
                ON LEFT(F.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
            WHERE P.SGG='{gu_select}' AND P.EMD='{dong_select}' AND F.STANDARD_YEAR_MONTH>='202401'
        """,
        "상권점수": f"""
            WITH T_ALL AS (
                SELECT LEFT(P.BJD_CODE,8) AS REGION_CODE, P.SGG||' '||P.EMD AS REGION,
                       AVG(F.VISITING_POPULATION) AS AVG_VISITING, AVG(C.TOTAL_SALES) AS AVG_TOTAL_SALES,
                       AVG(A.RATE_HIGHEND) AS RATE_HIGHEND,
                       AVG((P.AGE_20S+P.AGE_30S)/NULLIF(P.TOTAL,0)*100) AS YOUNG_RATIO
                FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
                JOIN SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F
                    ON LEFT(P.BJD_CODE,8)=LEFT(F.DISTRICT_CODE,8)
                JOIN SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C
                    ON LEFT(P.BJD_CODE,8)=LEFT(C.DISTRICT_CODE,8)
                JOIN SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO A
                    ON LEFT(P.BJD_CODE,8)=LEFT(A.DISTRICT_CODE,8)
                WHERE F.STANDARD_YEAR_MONTH>='202401' AND C.STANDARD_YEAR_MONTH>='202401'
                  AND A.STANDARD_YEAR_MONTH>='202401'
                GROUP BY LEFT(P.BJD_CODE,8), P.SGG||' '||P.EMD
                HAVING AVG(F.VISITING_POPULATION)>=100
            ),
            T_MAX AS (
                SELECT MAX(AVG_VISITING) AS MAX_VISITING, MAX(AVG_TOTAL_SALES) AS MAX_SALES,
                       MAX(RATE_HIGHEND) AS MAX_HIGHEND, MAX(YOUNG_RATIO) AS MAX_YOUNG FROM T_ALL
            ),
            T_SCORE AS (
                SELECT T_ALL.*, ROUND(
                    (AVG_VISITING/NULLIF(M.MAX_VISITING,0))*30
                    +(AVG_TOTAL_SALES/NULLIF(M.MAX_SALES,0))*30
                    +(RATE_HIGHEND/NULLIF(M.MAX_HIGHEND,0))*20
                    +(YOUNG_RATIO/NULLIF(M.MAX_YOUNG,0))*20, 2) AS TOTAL_SCORE
                FROM T_ALL, T_MAX M
            ),
            T_RANKED AS (
                SELECT *, RANK() OVER (ORDER BY TOTAL_SCORE DESC) AS SCORE_RANK,
                       COUNT(*) OVER() AS TOTAL_COUNT FROM T_SCORE
            )
            SELECT TOTAL_SCORE, SCORE_RANK, TOTAL_COUNT
            FROM T_RANKED WHERE REGION='{gu_select} {dong_select}'
        """
    }

    try:
        # ── 순차 실행
        seq_timings = {}
        seq_results = {}

        TOLERANCE = 1e-4  # 상대 오차 허용 한도: 0.01%

        def extract_row_signature(df):
            """첫 행의 모든 숫자형 컬럼을 raw float dict으로 반환 — 전 컬럼 비교용"""
            if df.empty:
                return None
            num_cols = df.select_dtypes(include='number').columns.tolist()
            return {col: float(df.iloc[0][col]) for col in num_cols}

        def is_close(a, b, tol=TOLERANCE):
            """부동소수점 상대 오차 비교 — 둘 다 None이면 일치, 한쪽만 None이면 불일치"""
            if a is None and b is None:
                return True
            if a is None or b is None:
                return False
            if math.isnan(a) and math.isnan(b):
                return True
            denom = max(abs(a), abs(b), 1e-10)
            return abs(a - b) / denom <= tol

        t_seq_total = time.time()
        for name, q in service_queries.items():
            t = time.time()
            df = session.sql(q).to_pandas()
            seq_timings[name] = round(time.time() - t, 2)
            seq_results[name] = extract_row_signature(df)
        seq_total = round(time.time() - t_seq_total, 2)

        # ── 병렬 실행
        def run_query(name_query):
            name, q = name_query
            t = time.time()
            df = session.sql(q).to_pandas()
            elapsed = round(time.time() - t, 2)
            return name, extract_row_signature(df), elapsed

        t_par_total = time.time()
        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(run_query, item) for item in service_queries.items()]
            par_results = {}
            par_timings = {}
            for f in as_completed(futures):
                name, value, elapsed = f.result()
                par_results[name] = value
                par_timings[name] = elapsed
        par_total = round(time.time() - t_par_total, 2)

        # ── 7-1. 결과 일관성 검증 (순차 == 병렬, 전 컬럼 비교)
        # 쿼리별로 불일치 컬럼명을 수집
        mismatch_detail = {}
        for name in service_queries:
            seq_sig = seq_results.get(name) or {}
            par_sig = par_results.get(name) or {}
            bad_cols = [
                col for col in seq_sig
                if not is_close(seq_sig.get(col), par_sig.get(col))
            ]
            if bad_cols:
                mismatch_detail[name] = bad_cols

        r = pass_fail(
            len(mismatch_detail) == 0,
            "순차 vs 병렬 결과 일관성 (전 컬럼 비교)",
            f"불일치 쿼리·컬럼: {mismatch_detail}" if mismatch_detail else "전체 컬럼 일치"
        )
        total_pass += r; total_fail += not r

        # ── 7-2. 병렬 실행이 순차보다 빠른지 검증
        speedup = round(seq_total / par_total, 2) if par_total > 0 else 0
        r = warn_check(
            par_total < seq_total,
            "병렬 실행이 순차보다 빠름 (성능 향상 확인)",
            f"순차: {seq_total}초 / 병렬: {par_total}초 / 속도향상: {speedup}x"
        )
        total_pass += r; total_warn += not r

        # ── 7-3. 병렬 실행이 단일 최대 쿼리 시간의 2배 이내 (오버헤드 감지)
        max_single = max(par_timings.values())
        r = warn_check(
            par_total <= max_single * 2,
            "병렬 오버헤드 정상 (최대 단일 쿼리 × 2 이내)",
            f"병렬 총시간: {par_total}초 / 단일 최대: {max_single}초"
        )
        total_pass += r; total_warn += not r

        # ── 실행 시간 상세 표 출력
        import pandas as pd
        st.markdown("**쿼리별 실행 시간 비교**")
        timing_rows = []
        for name in service_queries:
            seq_sig = seq_results.get(name) or {}
            par_sig = par_results.get(name) or {}
            bad_cols = mismatch_detail.get(name, [])
            col_count = len(seq_sig)
            if bad_cols:
                diff_info = ", ".join(
                    f"{col}(차이:{abs((seq_sig.get(col) or 0) - (par_sig.get(col) or 0)):.6f})"
                    for col in bad_cols
                )
                match_str = f"❌ 불일치: {diff_info}"
            else:
                match_str = "✅ 전체 일치"
            timing_rows.append({
                "쿼리": name,
                "순차(초)": seq_timings.get(name, "-"),
                "병렬(초)": par_timings.get(name, "-"),
                "비교 컬럼 수": col_count,
                "결과 일치": match_str
            })
        st.dataframe(pd.DataFrame(timing_rows), use_container_width=True, hide_index=True)
        st.info(f"⏱ 순차 합계: **{seq_total}초** / 병렬 합계: **{par_total}초** / 속도 향상: **{speedup}x**")

    except Exception as e:
        st.error(f"❌ FAIL | TEST 7 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # TEST 8: ML Forecast 모델 및 예측 데이터 검증
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 📋 TEST 8: ML Forecast 모델 및 예측 데이터 검증")
    st.caption("이상치 제거 뷰 존재 여부 · 예측 테이블 정합성 · 예측값 현실성 · 이상치 제거 효과를 검증합니다")

    # ── 8-1. 이상치 제거 뷰 존재 여부
    st.markdown("**8-1. 이상치 제거 뷰 존재 여부**")
    for view_name in [
        "HACKATHON_APT_TIMESERIES_CLEAN",
        "HACKATHON_FLOAT_TIMESERIES_CLEAN",
        "HACKATHON_CARD_TIMESERIES_CLEAN"
    ]:
        try:
            df_view = session.sql(f"SELECT COUNT(*) AS CNT FROM {view_name}").to_pandas()
            cnt = int(df_view.iloc[0]['CNT'])
            r = pass_fail(cnt > 0, f"뷰 존재 및 데이터 있음: {view_name}", f"{cnt:,}행")
            total_pass += r; total_fail += not r
        except Exception as e:
            st.error(f"❌ FAIL | {view_name} 존재하지 않음: {e}")
            total_fail += 1

    # ── 8-2. 이상치 제거 효과 검증
    st.markdown("**8-2. 이상치 제거 효과 검증**")
    pairs = [
        ("HACKATHON_APT_TIMESERIES",   "HACKATHON_APT_TIMESERIES_CLEAN"),
        ("HACKATHON_FLOAT_TIMESERIES", "HACKATHON_FLOAT_TIMESERIES_CLEAN"),
        ("HACKATHON_CARD_TIMESERIES",  "HACKATHON_CARD_TIMESERIES_CLEAN"),
    ]
    for raw_tbl, clean_view in pairs:
        try:
            cnt_raw   = int(session.sql(f"SELECT COUNT(*) AS C FROM {raw_tbl}").to_pandas().iloc[0]['C'])
            cnt_clean = int(session.sql(f"SELECT COUNT(*) AS C FROM {clean_view}").to_pandas().iloc[0]['C'])
            removed   = cnt_raw - cnt_clean
            ratio     = round(removed / cnt_raw * 100, 1) if cnt_raw > 0 else 0
            r = pass_fail(
                0 <= ratio <= 30,
                f"이상치 제거 비율 정상 (0~30%): {clean_view}",
                f"원본 {cnt_raw:,}행 → CLEAN {cnt_clean:,}행 ({ratio}% 제거)"
            )
            total_pass += r; total_fail += not r
        except Exception as e:
            st.error(f"❌ FAIL | {clean_view} 비교 오류: {e}")
            total_fail += 1

    # ── 8-3. 예측 테이블 존재 및 행 수 검증
    st.markdown("**8-3. 예측 테이블 존재 및 행 수 검증**")
    forecast_tables = ["FORECAST_APT", "FORECAST_VISITING", "FORECAST_CARD"]
    for tbl in forecast_tables:
        try:
            df_fc = session.sql(f"SELECT COUNT(*) AS CNT FROM {tbl}").to_pandas()
            cnt = int(df_fc.iloc[0]['CNT'])
            r = pass_fail(cnt >= 6, f"예측 테이블 행 수 (최소 6행): {tbl}", f"{cnt:,}행")
            total_pass += r; total_fail += not r
        except Exception as e:
            st.error(f"❌ FAIL | {tbl} 존재하지 않음: {e}")
            total_fail += 1

    # ── 8-4. 예측 컬럼 구조 검증
    st.markdown("**8-4. 예측 컬럼 구조 검증**")
    for tbl in forecast_tables:
        try:
            df_sample = session.sql(f"SELECT * FROM {tbl} LIMIT 1").to_pandas()
            has_series    = 'SERIES'      in df_sample.columns
            has_ts        = 'TS'          in df_sample.columns
            has_forecast  = 'FORECAST'    in df_sample.columns
            has_lower     = 'LOWER_BOUND' in df_sample.columns
            has_upper     = 'UPPER_BOUND' in df_sample.columns
            all_cols = has_series and has_ts and has_forecast and has_lower and has_upper
            r = pass_fail(
                all_cols,
                f"예측 컬럼 구조 정상 (SERIES·TS·FORECAST·LOWER/UPPER_BOUND): {tbl}",
                f"컬럼: {list(df_sample.columns)}"
            )
            total_pass += r; total_fail += not r
        except Exception as e:
            st.error(f"❌ FAIL | {tbl} 컬럼 확인 오류: {e}")
            total_fail += 1

    # ── 8-5. 예측 기간 검증 (6개월치 존재)
    st.markdown("**8-5. 예측 기간 검증 (동네별 6개월치)**")
    for tbl in forecast_tables:
        try:
            df_period = session.sql(f"""
                SELECT TRIM(SERIES, '"') AS REGION_CODE,
                       COUNT(DISTINCT TS) AS MONTH_CNT
                FROM {tbl}
                GROUP BY 1
                ORDER BY MONTH_CNT ASC
                LIMIT 1
            """).to_pandas()
            if not df_period.empty:
                min_months = int(df_period.iloc[0]['MONTH_CNT'])
                r = pass_fail(
                    min_months == 6,
                    f"동네별 예측 6개월치 존재: {tbl}",
                    f"최소 {min_months}개월"
                )
                total_pass += r; total_fail += not r
        except Exception as e:
            st.error(f"❌ FAIL | {tbl} 기간 검증 오류: {e}")
            total_fail += 1

    # ── 8-6. 예측값 음수 비율 검증
    st.markdown("**8-6. 예측값 음수 비율 검증**")
    for tbl in forecast_tables:
        try:
            df_neg = session.sql(f"""
                SELECT COUNT(*) AS NEG_CNT,
                       (SELECT COUNT(*) FROM {tbl}) AS TOTAL_CNT
                FROM {tbl}
                WHERE FORECAST < 0
            """).to_pandas()
            neg   = int(df_neg.iloc[0]['NEG_CNT'])
            total = int(df_neg.iloc[0]['TOTAL_CNT'])
            ratio = round(neg / total * 100, 1) if total > 0 else 0
            r = warn_check(
                ratio < 10,
                f"음수 예측 비율 10% 미만: {tbl}",
                f"음수: {neg}행 / 전체: {total}행 ({ratio}%)"
            )
            total_pass += r; total_warn += not r
        except Exception as e:
            st.error(f"❌ FAIL | {tbl} 음수 검증 오류: {e}")
            total_fail += 1

    # ── 8-7. 예측값 현실성 검증 (성장률 이상치 탐지)
    st.markdown("**8-7. 예측 성장률 이상치 탐지**")
    try:
        df_growth = session.sql(f"""
            WITH
            APT_GROWTH AS (
                SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                       (AVG(F.FORECAST) - AVG(C.MEME_PRICE)) / NULLIF(AVG(C.MEME_PRICE), 0) * 100 AS GROWTH_PCT
                FROM FORECAST_APT F
                JOIN HACKATHON_APT_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
                GROUP BY 1
            ),
            CARD_GROWTH AS (
                SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                       (AVG(F.FORECAST) - AVG(C.TOTAL_SALES)) / NULLIF(AVG(C.TOTAL_SALES), 0) * 100 AS GROWTH_PCT
                FROM FORECAST_CARD F
                JOIN HACKATHON_CARD_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
                GROUP BY 1
            ),
            VISIT_GROWTH AS (
                SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                       (AVG(F.FORECAST) - AVG(C.VISITING)) / NULLIF(AVG(C.VISITING), 0) * 100 AS GROWTH_PCT
                FROM FORECAST_VISITING F
                JOIN HACKATHON_FLOAT_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
                GROUP BY 1
            )
            SELECT
                'APT'     AS TYPE, MAX(ABS(GROWTH_PCT)) AS MAX_ABS_GROWTH,
                SUM(CASE WHEN ABS(GROWTH_PCT) > 200 THEN 1 ELSE 0 END) AS OUTLIER_CNT
            FROM APT_GROWTH
            UNION ALL
            SELECT
                'CARD'    AS TYPE, MAX(ABS(GROWTH_PCT)),
                SUM(CASE WHEN ABS(GROWTH_PCT) > 200 THEN 1 ELSE 0 END)
            FROM CARD_GROWTH
            UNION ALL
            SELECT
                'VISITING' AS TYPE, MAX(ABS(GROWTH_PCT)),
                SUM(CASE WHEN ABS(GROWTH_PCT) > 200 THEN 1 ELSE 0 END)
            FROM VISIT_GROWTH
        """).to_pandas()

        for _, row in df_growth.iterrows():
            r = warn_check(
                int(row['OUTLIER_CNT']) == 0,
                f"{row['TYPE']} 예측 성장률 이상치 없음 (±200% 이내)",
                f"최대 절댓값: {round(row['MAX_ABS_GROWTH'],1)}% / 이상치 동네 수: {int(row['OUTLIER_CNT'])}개"
            )
            total_pass += r; total_warn += not r

    except Exception as e:
        st.error(f"❌ FAIL | 성장률 이상치 검증 오류: {e}")
        total_fail += 1

    # ── 8-8. 신뢰구간 정합성 검증
    st.markdown("**8-8. 신뢰구간 정합성 검증**")
    for tbl in forecast_tables:
        try:
            df_ci = session.sql(f"""
                SELECT COUNT(*) AS INVALID_CNT
                FROM {tbl}
                WHERE FORECAST < LOWER_BOUND OR FORECAST > UPPER_BOUND
            """).to_pandas()
            invalid = int(df_ci.iloc[0]['INVALID_CNT'])
            r = pass_fail(
                invalid == 0,
                f"신뢰구간 정합성 (LOWER ≤ FORECAST ≤ UPPER): {tbl}",
                f"위반 행: {invalid}개"
            )
            total_pass += r; total_fail += not r
        except Exception as e:
            st.error(f"❌ FAIL | {tbl} 신뢰구간 검증 오류: {e}")
            total_fail += 1

    # ── 8-9. FUTURE_SCORE 범위 및 동네 수 검증
    st.markdown("**8-9. FUTURE_SCORE 범위 및 동네 수 검증**")
    try:
        df_fscore = session.sql(f"""
            WITH
            APT_GROWTH AS (
                SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                       (AVG(F.FORECAST) - AVG(C.MEME_PRICE)) / NULLIF(AVG(C.MEME_PRICE), 0) * 100 AS APT_GROWTH_PCT
                FROM FORECAST_APT F
                JOIN HACKATHON_APT_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
                GROUP BY 1
            ),
            VISIT_GROWTH AS (
                SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                       (AVG(F.FORECAST) - AVG(C.VISITING)) / NULLIF(AVG(C.VISITING), 0) * 100 AS VISIT_GROWTH_PCT
                FROM FORECAST_VISITING F
                JOIN HACKATHON_FLOAT_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
                GROUP BY 1
            ),
            CARD_GROWTH AS (
                SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                       (AVG(F.FORECAST) - AVG(C.TOTAL_SALES)) / NULLIF(AVG(C.TOTAL_SALES), 0) * 100 AS CARD_GROWTH_PCT
                FROM FORECAST_CARD F
                JOIN HACKATHON_CARD_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
                GROUP BY 1
            ),
            T_MAX AS (
                SELECT
                    MAX(CASE WHEN A.APT_GROWTH_PCT  > 0 THEN A.APT_GROWTH_PCT  END) AS MAX_APT,
                    MAX(CASE WHEN V.VISIT_GROWTH_PCT > 0 THEN V.VISIT_GROWTH_PCT END) AS MAX_VISIT,
                    MAX(CASE WHEN C.CARD_GROWTH_PCT  > 0 THEN C.CARD_GROWTH_PCT END) AS MAX_CARD
                FROM APT_GROWTH A
                JOIN VISIT_GROWTH V ON A.REGION_CODE = V.REGION_CODE
                JOIN CARD_GROWTH  C ON A.REGION_CODE = C.REGION_CODE
            ),
            SCORED AS (
                SELECT
                    ROUND(
                        (CASE WHEN A.APT_GROWTH_PCT  > 0 THEN A.APT_GROWTH_PCT  / NULLIF(M.MAX_APT,   0) ELSE 0 END) * 35
                      + (CASE WHEN V.VISIT_GROWTH_PCT > 0 THEN V.VISIT_GROWTH_PCT / NULLIF(M.MAX_VISIT, 0) ELSE 0 END) * 35
                      + (CASE WHEN C.CARD_GROWTH_PCT  > 0 THEN C.CARD_GROWTH_PCT  / NULLIF(M.MAX_CARD,  0) ELSE 0 END) * 30
                    , 2) AS FUTURE_SCORE
                FROM APT_GROWTH A
                JOIN VISIT_GROWTH V ON A.REGION_CODE = V.REGION_CODE
                JOIN CARD_GROWTH  C ON A.REGION_CODE = C.REGION_CODE
                CROSS JOIN T_MAX M
            )
            SELECT
                COUNT(*)                                        AS TOTAL_REGIONS,
                MIN(FUTURE_SCORE)                               AS MIN_SCORE,
                MAX(FUTURE_SCORE)                               AS MAX_SCORE,
                AVG(FUTURE_SCORE)                               AS AVG_SCORE,
                SUM(CASE WHEN FUTURE_SCORE < 0
                          OR FUTURE_SCORE > 100 THEN 1 ELSE 0 END) AS OUT_OF_RANGE
            FROM SCORED
        """).to_pandas()

        row = df_fscore.iloc[0]
        total_regions = int(row['TOTAL_REGIONS'])
        min_score     = round(float(row['MIN_SCORE']), 2)
        max_score     = round(float(row['MAX_SCORE']), 2)
        avg_score     = round(float(row['AVG_SCORE']), 2)
        out_of_range  = int(row['OUT_OF_RANGE'])

        r = pass_fail(total_regions >= 10, "FUTURE_SCORE 산출 동네 수 (최소 10개)", f"{total_regions}개 동네")
        total_pass += r; total_fail += not r

        r = pass_fail(out_of_range == 0, "FUTURE_SCORE 범위 정상 (0~100점)", f"범위 위반: {out_of_range}개")
        total_pass += r; total_fail += not r

        r = pass_fail(max_score > 0, "FUTURE_SCORE 최대값 > 0 (정규화 정상)", f"최소: {min_score} / 최대: {max_score} / 평균: {avg_score}")
        total_pass += r; total_fail += not r

    except Exception as e:
        st.error(f"❌ FAIL | FUTURE_SCORE 검증 오류: {e}")
        total_fail += 1

    # ════════════════════════════════════════════
    # 최종 결과 요약
    # ════════════════════════════════════════════
    st.markdown("---")
    st.markdown("### 🏁 테스트 결과 요약")

    col1, col2, col3 = st.columns(3)
    with col1: st.metric("✅ PASS", total_pass)
    with col2: st.metric("❌ FAIL", total_fail)
    with col3: st.metric("⚠️ WARN", total_warn)

    total_tests = total_pass + total_fail + total_warn
    pass_rate = round(total_pass / total_tests * 100, 1) if total_tests > 0 else 0

    if total_fail == 0:
        st.success(f"🎉 전체 테스트 통과! PASS율 {pass_rate}% ({total_pass}/{total_tests})")
    else:
        st.error(f"⚠️ 일부 테스트 실패. PASS율 {pass_rate}% ({total_pass}/{total_tests}) — FAIL 항목을 확인하세요.")

    # ── 시각화 대시보드
    st.markdown("#### 📊 테스트 결과 시각화")

    if results_log:
        import pandas as pd

        status_order = ["PASS", "FAIL", "WARN"]
        status_color = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️"}

        df_viz = pd.DataFrame(results_log)
        df_viz["결과"] = df_viz["status"].map(status_color) + " " + df_viz["status"]

        df_table = df_viz[["label", "결과"]].rename(columns={"label": "테스트 항목"})
        st.dataframe(df_table, use_container_width=True, hide_index=True)

        st.markdown("**결과 분포**")
        counts = df_viz["status"].value_counts().reindex(status_order, fill_value=0)
        df_counts = pd.DataFrame({"건수": counts})
        st.bar_chart(df_counts)
import streamlit as st
from snowflake.snowpark.context import get_active_session

session = get_active_session()

st.set_page_config(page_title="서울 상권 분석 서비스", page_icon="📍", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap');
    html, body, [class*="css"] { font-family: 'Noto Sans KR', sans-serif; }

    .main-title { font-size: 2rem; font-weight: 700; color: #ffffff; margin-bottom: 0.2rem; }
    .main-subtitle { font-size: 1rem; color: #d1d5db; margin-bottom: 2rem; }

    .grade-S { background: linear-gradient(135deg, #f59e0b, #ef4444); color: white; border-radius: 12px; padding: 1rem 1.5rem; text-align: center; font-size: 2rem; font-weight: 900; }
    .grade-A { background: linear-gradient(135deg, #3b82f6, #6366f1); color: white; border-radius: 12px; padding: 1rem 1.5rem; text-align: center; font-size: 2rem; font-weight: 900; }
    .grade-B { background: linear-gradient(135deg, #10b981, #059669); color: white; border-radius: 12px; padding: 1rem 1.5rem; text-align: center; font-size: 2rem; font-weight: 900; }
    .grade-C { background: linear-gradient(135deg, #94a3b8, #64748b); color: white; border-radius: 12px; padding: 1rem 1.5rem; text-align: center; font-size: 2rem; font-weight: 900; }
    .grade-D { background: linear-gradient(135deg, #6b7280, #374151); color: white; border-radius: 12px; padding: 1rem 1.5rem; text-align: center; font-size: 2rem; font-weight: 900; }

    .action-box { background: #f0fdf4; border-left: 4px solid #10b981; border-radius: 8px; padding: 1rem 1.2rem; margin: 0.75rem 0; color: #374151;}
    .action-box.warning { background: #fef9c3; border-left-color: #f59e0b; }
    .action-box.danger { background: #fef2f2; border-left-color: #ef4444; }
    .action-box.blue { background: #eff6ff; border-left-color: #3b82f6; }

    .anomaly-box { background: #fff7ed; border-left: 4px solid #f97316; border-radius: 8px; padding: 1rem 1.2rem; margin: 0.6rem 0; }
    .anomaly-box.critical { background: #fef2f2; border-left-color: #ef4444; }

    .profile-tag { display: inline-block; background: #3b82f6; color: white; border-radius: 20px; padding: 4px 14px; font-size: 0.85rem; margin: 4px; font-weight: 500; }
    .profile-tag.green { background: #10b981; }
    .profile-tag.purple { background: #8b5cf6; }
    .profile-tag.orange { background: #f59e0b; }
    .profile-tag.red { background: #ef4444; }

    .insight-box { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-radius: 12px; padding: 1.5rem; margin-top: 1.5rem; }
    .insight-box h4 { margin-top: 0; font-size: 1rem; opacity: 0.85; }

    .rank-badge { display: inline-block; width: 28px; height: 28px; border-radius: 50%; background: #1a1a2e; color: white; text-align: center; line-height: 28px; font-weight: 700; font-size: 0.85rem; margin-right: 8px; }
    .rank-badge.gold { background: #f59e0b; }
    .rank-badge.silver { background: #94a3b8; }
    .rank-badge.bronze { background: #b45309; }

    .trend-up { color: #10b981; font-weight: 600; }
    .trend-down { color: #ef4444; font-weight: 600; }
    .trend-flat { color: #6b7280; font-weight: 600; }

    .compare-win { background: #f0fdf4; border-radius: 8px; padding: 0.4rem 0.8rem; color: #065f46; font-weight: 600; font-size: 0.85rem; display: inline-block; }
    .compare-lose { background: #fef2f2; border-radius: 8px; padding: 0.4rem 0.8rem; color: #991b1b; font-weight: 600; font-size: 0.85rem; display: inline-block; }
    .compare-tie { background: #f1f5f9; border-radius: 8px; padding: 0.4rem 0.8rem; color: #475569; font-weight: 600; font-size: 0.85rem; display: inline-block; }

    .section-gap { margin-top: 2rem; margin-bottom: 0.5rem; }

    .stTabs [data-baseweb="tab-list"] { gap: 16px; background: #f1f5f9; padding: 8px 12px; border-radius: 12px; }
    .stTabs [data-baseweb="tab"] { border-radius: 8px; font-weight: 500; color: #64748b; padding: 8px 20px; }
    .stTabs [aria-selected="true"] { background: white !important; color: #1a1a2e !important; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }

    .result-section { margin-top: 2rem; margin-bottom: 1rem; }
    .metric-row { margin-bottom: 1.5rem; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">📍 서울 동네별 소비 패턴 및 인구 트렌드 기반 상권 추천 서비스</div>', unsafe_allow_html=True)
st.markdown('<div class="main-subtitle">서초구 · 영등포구 · 중구 | 마케터와 창업자를 위한 데이터 기반 상권 인사이트</div>', unsafe_allow_html=True)

DISTRICT_MAP = {
    "서초구": ["내곡동","반포동","방배동","서초동","신원동","양재동","염곡동","우면동","원지동","잠원동"],
    "영등포구": ["당산동","당산동1가","당산동2가","당산동3가","당산동4가","당산동5가","당산동6가","대림동","도림동","문래동1가","문래동2가","문래동3가","문래동4가","문래동5가","문래동6가","신길동","양평동","양평동1가","양평동2가","양평동3가","양평동4가","양평동5가","양평동6가","양화동","여의도동","영등포동","영등포동1가","영등포동2가","영등포동3가","영등포동4가","영등포동5가","영등포동6가","영등포동7가","영등포동8가"],
    "중구": ["광희동1가","광희동2가","남대문로1가","남대문로2가","남대문로3가","남대문로4가","남대문로5가","남산동1가","남산동2가","남산동3가","남창동","남학동","다동","만리동1가","만리동2가","명동1가","명동2가","무교동","무학동","묵정동","방산동","봉래동1가","봉래동2가","북창동","산림동","삼각동","서소문동","소공동","수표동","수하동","순화동","신당동","쌍림동","예관동","예장동","오장동","을지로1가","을지로2가","을지로3가","을지로4가","을지로5가","을지로6가","을지로7가","의주로1가","의주로2가","인현동1가","인현동2가","입정동","장교동","장충동1가","장충동2가","저동1가","저동2가","정동","주교동","주자동","중림동","초동","충무로1가","충무로2가","충무로3가","충무로4가","충무로5가","충정로1가","태평로1가","태평로2가","필동1가","필동2가","필동3가","황학동","회현동1가","회현동2가","회현동3가","흥인동"]
}

def call_cortex(prompt):
    try:
        result = session.sql(
            f"SELECT SNOWFLAKE.CORTEX.COMPLETE('llama3.1-70b', $${prompt}$$)"
        ).collect()[0][0]
        return result
    except Exception as e:
        return f"AI 분석 오류: {str(e)}"

def fmt_trend(v):
    if v > 0: return f'<span class="trend-up">▲ {v}%</span>'
    elif v < 0: return f'<span class="trend-down">▼ {abs(v)}%</span>'
    else: return '<span class="trend-flat">→ 변화없음</span>'

def get_grade(score, is_future=False):
    if is_future:
        if score >= 50:   return "S", "🔥 최유망 상권", "grade-S"
        elif score >= 35: return "A", "⭐ 유망 상권",  "grade-A"
        elif score >= 20: return "B", "✅ 양호 상권",  "grade-B"
        elif score >= 10: return "C", "📌 보통 상권",  "grade-C"
        else:             return "D", "⚠️ 주의 상권",  "grade-D"
    else:
        if score >= 80:   return "S", "🔥 최우수 상권", "grade-S"
        elif score >= 60: return "A", "⭐ 우수 상권",   "grade-A"
        elif score >= 40: return "B", "✅ 양호 상권",   "grade-B"
        elif score >= 20: return "C", "📌 보통 상권",   "grade-C"
        else:             return "D", "⚠️ 주의 상권",   "grade-D"

def get_action_recommendations(income, highend, visiting, young_ratio, specialized, weak, young_trend):
    actions = []
    if income and highend:
        if income > 5.0 and highend > 15:
            actions.append(("✅ 추천", "action-box", f"고소득층 밀집 동네 (평균 {income}억원, 고소득 비율 {highend}%). 프리미엄 브랜드 입점 및 객단가 높은 업종 적합"))
        elif income > 5.0:
            actions.append(("✅ 추천", "action-box", f"평균 소득 높은 동네 ({income}억원). 중고가 포지셔닝 유효, 품질 강조 전략 권장"))
        elif income > 3.5:
            actions.append(("✅ 추천", "action-box", f"중산층 중심 동네 ({income}억원). 가성비와 품질을 동시에 강조하는 중가 브랜드 전략 권장"))
        else:
            actions.append(("📌 참고", "action-box blue", f"평균 소득 낮은 편 ({income}억원). 가격 경쟁력 중심 전략 필요, 고가 업종 진입 시 주의"))
    if visiting:
        if visiting > 1000:
            actions.append(("✅ 추천", "action-box", f"유동인구 풍부 ({visiting:,}명/월). 오프라인 팝업스토어·체험형 마케팅 효과 높음"))
        elif visiting < 200:
            actions.append(("⚠️ 주의", "action-box warning", f"방문인구 적음 ({visiting:,}명/월). 신규 고객 유입 어려울 수 있어 단골 기반 업종(의원·학원) 고려"))
    if young_ratio and young_ratio > 30:
        actions.append(("✅ 추천", "action-box", f"20-30대 비율 높음 ({young_ratio}%). SNS 마케팅 채널 활용, 트렌디한 F&B·뷰티·라이프스타일 업종 유망"))
    for name, diff in specialized[:2]:
        if diff and diff > 10:
            actions.append(("✅ 추천", "action-box", f"{name} 강한 특화 동네 (+{diff}%p). 해당 업종 내 차별화된 프리미엄 포지셔닝 권장"))
        elif diff and diff > 3:
            actions.append(("📌 참고", "action-box blue", f"{name} 소비 활발 (+{diff}%p). 경쟁 심화 가능성 있어 틈새 시장 공략 필요"))
    for name, diff in weak[:1]:
        if diff and diff < -3:
            actions.append(("💡 블루오션", "action-box", f"{name} 평균 대비 {diff}%p 낮음. 수요 대비 공급 부족 가능성 → 선점 기회"))
    if young_trend:
        if young_trend > 5:
            actions.append(("🚀 성장", "action-box", f"젊은층 유입 +{young_trend}% 증가 중. 상권 성장 초입 → 지금이 진입 적기"))
        elif young_trend < -5:
            actions.append(("⚠️ 주의", "action-box warning", f"젊은층 이탈 {young_trend}% 감소 중. 중장년 타겟 전략 또는 고정 고객 업종 필요"))
    return actions

def detect_anomalies(gu, dong):
    query = f"""
    WITH T_FLOAT AS (
        SELECT F.STANDARD_YEAR_MONTH,
               AVG(F.VISITING_POPULATION) AS VISITING,
               LAG(AVG(F.VISITING_POPULATION)) OVER (ORDER BY F.STANDARD_YEAR_MONTH) AS PREV_VISITING
        FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F
        JOIN KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
            ON LEFT(F.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
        WHERE P.SGG='{gu}' AND P.EMD='{dong}'
        GROUP BY F.STANDARD_YEAR_MONTH
    ),
    T_CARD AS (
        SELECT C.STANDARD_YEAR_MONTH,
               AVG(C.TOTAL_SALES) AS SALES,
               LAG(AVG(C.TOTAL_SALES)) OVER (ORDER BY C.STANDARD_YEAR_MONTH) AS PREV_SALES
        FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C
        JOIN KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H P
            ON LEFT(C.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
        WHERE P.SGG='{gu}' AND P.EMD='{dong}'
        GROUP BY C.STANDARD_YEAR_MONTH
    )
    SELECT F.STANDARD_YEAR_MONTH,
           ROUND((F.VISITING - F.PREV_VISITING) / NULLIF(F.PREV_VISITING,0) * 100, 1) AS VISITING_CHANGE_PCT,
           ROUND((C.SALES - C.PREV_SALES) / NULLIF(C.PREV_SALES,0) * 100, 1) AS SALES_CHANGE_PCT
    FROM T_FLOAT F JOIN T_CARD C ON F.STANDARD_YEAR_MONTH=C.STANDARD_YEAR_MONTH
    WHERE F.PREV_VISITING IS NOT NULL
    ORDER BY F.STANDARD_YEAR_MONTH DESC
    LIMIT 12
    """
    try:
        df = session.sql(query).to_pandas()
        anomalies = []
        for _, row in df.iterrows():
            ym = row['STANDARD_YEAR_MONTH']
            v_chg = row['VISITING_CHANGE_PCT']
            s_chg = row['SALES_CHANGE_PCT']
            if v_chg is not None and abs(float(v_chg)) >= 100:
                severity = "critical" if abs(float(v_chg)) >= 200 else ""
                direction = "급등" if float(v_chg) > 0 else "급락"
                anomalies.append((severity, f"🚨 [{ym}] 방문인구 전월 대비 {direction} {v_chg:+.1f}% — 데이터 오류 또는 특이 이벤트 가능성"))
            if s_chg is not None and abs(float(s_chg)) >= 100:
                severity = "critical" if abs(float(s_chg)) >= 200 else ""
                direction = "급등" if float(s_chg) > 0 else "급락"
                anomalies.append((severity, f"🚨 [{ym}] 소비액 전월 대비 {direction} {s_chg:+.1f}% — 데이터 오류 또는 특이 이벤트 가능성"))
        return anomalies, df
    except Exception as e:
        return [], None

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 뜨는 동네 전망",
    "🏘 동네 분석 · 상권 진단",
    "⚖️ 동네 비교 분석",
    "🎯 타겟 기반 동네 추천",
])

# ════════════════════════════════════════════════
# 탭 1: 뜨는 동네 전망
# ════════════════════════════════════════════════
with tab1:
    st.subheader("📈 뜨는 동네 전망")
    st.write("지금 뜨는 동네는 실측 데이터, 앞으로 뜰 동네는 Snowflake ML Forecast 예측 기반으로 분석합니다.")
    view_mode = st.radio("분석 모드", ["🔥 지금 뜨는 동네","🚀 앞으로 뜰 동네","📊 현재 vs 미래 비교"], horizontal=True, key="tab1_mode")

    if st.button("전망 분석하기", key="btn_tab1"):
        query_trend = """
        WITH T_POP AS (
            SELECT LEFT(BJD_CODE,8) AS REGION_CODE, SGG||' '||EMD AS REGION,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN (AGE_20S+AGE_30S)/NULLIF(TOTAL,0)*100 ELSE NULL END) AS CURRENT_YOUNG_RATIO,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN AGE_20S+AGE_30S ELSE NULL END) AS RECENT_YOUNG,
                   AVG(CASE WHEN YYYYMMDD<'2024-01-01' THEN AGE_20S+AGE_30S ELSE NULL END) AS PAST_YOUNG
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
            GROUP BY LEFT(BJD_CODE,8), SGG||' '||EMD
        ),
        T_APT AS (
            SELECT LEFT(BJD_CODE,8) AS REGION_CODE,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN MEME_PRICE_PER_SUPPLY_PYEONG ELSE NULL END) AS CURRENT_MEME,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN MEME_PRICE_PER_SUPPLY_PYEONG ELSE NULL END) -
                   AVG(CASE WHEN YYYYMMDD<'2024-01-01' THEN MEME_PRICE_PER_SUPPLY_PYEONG ELSE NULL END) AS MEME_GAP,
                   AVG(CASE WHEN YYYYMMDD<'2024-01-01' THEN MEME_PRICE_PER_SUPPLY_PYEONG ELSE NULL END) AS PAST_MEME
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_APT_RICHGO_MARKET_PRICE_M_H
            GROUP BY LEFT(BJD_CODE,8)
        ),
        T_FLOAT AS (
            SELECT LEFT(DISTRICT_CODE,8) AS REGION_CODE,
                   AVG(CASE WHEN STANDARD_YEAR_MONTH>='202401' THEN VISITING_POPULATION ELSE NULL END) AS RECENT_VISITING,
                   AVG(CASE WHEN STANDARD_YEAR_MONTH<'202401' THEN VISITING_POPULATION ELSE NULL END) AS PAST_VISITING,
                   AVG(VISITING_POPULATION) AS AVG_VISITING
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO
            GROUP BY LEFT(DISTRICT_CODE,8) HAVING AVG(VISITING_POPULATION)>=100
        ),
        T_CARD AS (
            SELECT LEFT(DISTRICT_CODE,8) AS REGION_CODE, AVG(TOTAL_SALES) AS AVG_TOTAL_SALES,
                   AVG(CASE WHEN STANDARD_YEAR_MONTH>='202401' THEN TOTAL_SALES ELSE NULL END) AS RECENT_SALES,
                   AVG(CASE WHEN STANDARD_YEAR_MONTH<'202401' THEN TOTAL_SALES ELSE NULL END) AS PAST_SALES
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO
            GROUP BY LEFT(DISTRICT_CODE,8)
        ),
        T_BASE AS (
            SELECT P.REGION_CODE, P.REGION, P.CURRENT_YOUNG_RATIO,
                   CASE WHEN P.PAST_YOUNG>0 THEN (P.RECENT_YOUNG-P.PAST_YOUNG)/P.PAST_YOUNG*100 ELSE 0 END AS YOUNG_GROWTH_PCT,
                   CASE WHEN A.PAST_MEME>0 THEN A.MEME_GAP/A.PAST_MEME*100 ELSE 0 END AS APT_GROWTH_PCT,
                   A.CURRENT_MEME,
                   CASE WHEN F.PAST_VISITING>0 THEN (F.RECENT_VISITING-F.PAST_VISITING)/F.PAST_VISITING*100 ELSE 0 END AS VISITING_GROWTH_PCT,
                   F.AVG_VISITING, C.AVG_TOTAL_SALES,
                   CASE WHEN C.PAST_SALES>0 THEN (C.RECENT_SALES-C.PAST_SALES)/C.PAST_SALES*100 ELSE 0 END AS SALES_GROWTH_PCT
            FROM T_POP P JOIN T_APT A ON P.REGION_CODE=A.REGION_CODE
            JOIN T_FLOAT F ON P.REGION_CODE=F.REGION_CODE
            JOIN T_CARD C ON P.REGION_CODE=C.REGION_CODE
        ),
        T_MAX AS (
            SELECT MAX(AVG_VISITING) AS MAX_VISITING, MAX(AVG_TOTAL_SALES) AS MAX_SALES,
                   MAX(CURRENT_YOUNG_RATIO) AS MAX_YOUNG_RATIO,
                   MAX(CASE WHEN YOUNG_GROWTH_PCT>0 THEN YOUNG_GROWTH_PCT END) AS MAX_YOUNG_GROWTH,
                   MAX(CASE WHEN APT_GROWTH_PCT>0 THEN APT_GROWTH_PCT END) AS MAX_APT_GROWTH,
                   MAX(CASE WHEN VISITING_GROWTH_PCT>0 THEN VISITING_GROWTH_PCT END) AS MAX_VISITING_GROWTH
            FROM T_BASE
        ),
        T_SCORE AS (
            SELECT B.*,
                ROUND((B.AVG_VISITING/NULLIF(M.MAX_VISITING,0))*35+(B.AVG_TOTAL_SALES/NULLIF(M.MAX_SALES,0))*35+(B.CURRENT_YOUNG_RATIO/NULLIF(M.MAX_YOUNG_RATIO,0))*30,2) AS CURRENT_SCORE
            FROM T_BASE B, T_MAX M
        )
        SELECT REGION, REGION_CODE,
               ROUND(CURRENT_YOUNG_RATIO,1) AS YOUNG_RATIO_PCT,
               ROUND(YOUNG_GROWTH_PCT,1) AS YOUNG_GROWTH_PCT,
               ROUND(APT_GROWTH_PCT,1) AS APT_GROWTH_PCT,
               ROUND(VISITING_GROWTH_PCT,1) AS VISITING_GROWTH_PCT,
               ROUND(SALES_GROWTH_PCT,1) AS SALES_GROWTH_PCT,
               ROUND(CURRENT_MEME,0) AS CURRENT_MEME_PRICE,
               ROUND(AVG_VISITING,0) AS AVG_VISITING,
               ROUND(AVG_TOTAL_SALES,0) AS AVG_TOTAL_SALES,
               ROUND(CURRENT_SCORE,2) AS CURRENT_SCORE
        FROM T_SCORE ORDER BY CURRENT_SCORE DESC
        """

        query_future = """
        WITH
        APT_GROWTH AS (
            SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                   AVG(F.FORECAST) AS PRED_APT,
                   (AVG(F.FORECAST) - AVG(C.MEME_PRICE)) / NULLIF(AVG(C.MEME_PRICE), 0) * 100 AS APT_GROWTH_PCT
            FROM FORECAST_APT F
            JOIN HACKATHON_APT_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
            GROUP BY 1
        ),
        VISIT_GROWTH AS (
            SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                   AVG(F.FORECAST) AS PRED_VISITING,
                   (AVG(F.FORECAST) - AVG(C.VISITING)) / NULLIF(AVG(C.VISITING), 0) * 100 AS VISIT_GROWTH_PCT
            FROM FORECAST_VISITING F
            JOIN HACKATHON_FLOAT_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
            GROUP BY 1
        ),
        CARD_GROWTH AS (
            SELECT TRIM(F.SERIES, '"') AS REGION_CODE,
                   AVG(F.FORECAST) AS PRED_SALES,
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
        )
        SELECT A.REGION_CODE,
               ROUND(A.APT_GROWTH_PCT,  1) AS PRED_APT_GROWTH_PCT,
               ROUND(V.VISIT_GROWTH_PCT, 1) AS PRED_VISIT_GROWTH_PCT,
               ROUND(C.CARD_GROWTH_PCT,  1) AS PRED_CARD_GROWTH_PCT,
               ROUND(
                   (CASE WHEN A.APT_GROWTH_PCT  > 0 THEN A.APT_GROWTH_PCT  / NULLIF(M.MAX_APT,   0) ELSE 0 END) * 35
                 + (CASE WHEN V.VISIT_GROWTH_PCT > 0 THEN V.VISIT_GROWTH_PCT / NULLIF(M.MAX_VISIT, 0) ELSE 0 END) * 35
                 + (CASE WHEN C.CARD_GROWTH_PCT  > 0 THEN C.CARD_GROWTH_PCT  / NULLIF(M.MAX_CARD,  0) ELSE 0 END) * 30
               , 2) AS FUTURE_SCORE
        FROM APT_GROWTH A
        JOIN VISIT_GROWTH V ON A.REGION_CODE = V.REGION_CODE
        JOIN CARD_GROWTH  C ON A.REGION_CODE = C.REGION_CODE
        CROSS JOIN T_MAX M
        ORDER BY FUTURE_SCORE DESC
        """

        with st.spinner("📊 분석 중..."):
            try:
                df_current = session.sql(query_trend).to_pandas()
                df_future  = session.sql(query_future).to_pandas()
                df_trend = df_current.merge(df_future, on="REGION_CODE", how="inner")

                if view_mode == "🔥 지금 뜨는 동네":
                    df_show     = df_trend.sort_values("CURRENT_SCORE", ascending=False).head(10)
                    score_col   = "CURRENT_SCORE"
                    score_label = "현재 상권 점수"
                    st.markdown("### 🔥 지금 뜨는 동네 TOP 10")
                    st.caption("현재 방문인구(35%) + 소비 규모(35%) + 젊은 인구 비율(30%) 기준")

                elif view_mode == "🚀 앞으로 뜰 동네":
                    df_show     = df_trend.sort_values("FUTURE_SCORE", ascending=False).head(10)
                    score_col   = "FUTURE_SCORE"
                    score_label = "ML 예측 미래 점수"
                    st.markdown("### 🚀 앞으로 뜰 동네 TOP 10")
                    st.caption("Snowflake ML Forecast 예측 기반 · 아파트(35%) + 유동인구(35%) + 카드소비(30%) 증가율")

                else:
                    st.markdown("### 📊 현재 상권 vs 미래 전망 비교")
                    st.caption("현재 강한 동네와 앞으로 뜰 동네가 다를 수 있습니다")
                    col_now, col_future = st.columns(2)
                    with col_now:
                        st.markdown("**🔥 현재 상권 TOP 5**")
                        top_now = df_trend.sort_values("CURRENT_SCORE", ascending=False).head(5)[["REGION","CURRENT_SCORE"]].copy()
                        top_now.columns = ["동네","현재 점수"]
                        top_now["등급"] = top_now["현재 점수"].apply(lambda x: get_grade(x)[0])
                        st.dataframe(top_now, use_container_width=True, hide_index=True)
                    with col_future:
                        st.markdown("**🚀 미래 전망 TOP 5**")
                        top_future = df_trend.sort_values("FUTURE_SCORE", ascending=False).head(5)[["REGION","FUTURE_SCORE"]].copy()
                        top_future.columns = ["동네","미래 점수"]
                        top_future["등급"] = top_future["미래 점수"].apply(lambda x: get_grade(x, is_future=True)[0])
                        st.dataframe(top_future, use_container_width=True, hide_index=True)
                    st.divider()
                    st.markdown("#### 💎 숨은 기회 동네 (현재 낮지만 미래 유망)")
                    df_trend["OPPORTUNITY"] = df_trend["FUTURE_SCORE"] - df_trend["CURRENT_SCORE"]
                    df_opp = df_trend[df_trend["OPPORTUNITY"] > 0].sort_values("OPPORTUNITY", ascending=False).head(3)
                    for _, row in df_opp.iterrows():
                        st.markdown(
                            f'<div class="action-box blue">💎 <strong>{row["REGION"]}</strong> '
                            f'— 현재 {row["CURRENT_SCORE"]}점 → 미래 {row["FUTURE_SCORE"]}점 '
                            f'(+{round(row["OPPORTUNITY"],1)}점 격차) · 선점 추천</div>',
                            unsafe_allow_html=True
                        )
                    df_show   = df_trend.sort_values("CURRENT_SCORE", ascending=False).head(10)
                    score_col = "CURRENT_SCORE"
                    score_label = "현재 점수"

                for rank, (_, row) in enumerate(df_show.iterrows(), start=1):
                    badge_class = "gold" if rank == 1 else ("silver" if rank == 2 else ("bronze" if rank == 3 else ""))
                    grade, grade_label, _ = get_grade(
                        row[score_col],
                        is_future=(view_mode != "🔥 지금 뜨는 동네")
                    )
                    with st.container():
                        col_rank, col_info, col_score = st.columns([1, 6, 2])
                        with col_rank:
                            st.markdown(f'<div class="rank-badge {badge_class}">{rank}</div>', unsafe_allow_html=True)
                        with col_info:
                            if view_mode == "🔥 지금 뜨는 동네":
                                st.markdown(
                                    f"**{row['REGION']}** `등급 {grade}`\n"
                                    f"젊은층 유입 {fmt_trend(row['YOUNG_GROWTH_PCT'])} · 아파트 {fmt_trend(row['APT_GROWTH_PCT'])} · 방문인구 {fmt_trend(row['VISITING_GROWTH_PCT'])}\n"
                                    f"소비 성장 {fmt_trend(row['SALES_GROWTH_PCT'])} · 현재 방문인구 {int(row['AVG_VISITING']):,}명 · 평당 매매가 {row['CURRENT_MEME_PRICE']:,.0f}만원",
                                    unsafe_allow_html=True
                                )
                            else:
                                st.markdown(
                                    f"**{row['REGION']}** `등급 {grade}`\n"
                                    f"아파트 예측 {fmt_trend(row['PRED_APT_GROWTH_PCT'])} · 유동인구 예측 {fmt_trend(row['PRED_VISIT_GROWTH_PCT'])} · 소비 예측 {fmt_trend(row['PRED_CARD_GROWTH_PCT'])}\n"
                                    f"현재 방문인구 {int(row['AVG_VISITING']):,}명 · 젊은층 비율 {row['YOUNG_RATIO_PCT']}%",
                                    unsafe_allow_html=True
                                )
                        with col_score:
                            st.metric(score_label, f"{row[score_col]}점")
                        st.divider()

                top3       = df_trend.sort_values(score_col, ascending=False).head(3)
                top3_names = ", ".join(top3["REGION"].tolist())
                top1       = top3.iloc[0]

                st.divider()
                st.markdown("#### 🤖 Cortex AI 전망 분석")

                if view_mode == "🔥 지금 뜨는 동네":
                    ai_prompt = f"""너는 상권 분석 전문가야. 반드시 한국어로만 답변해. 영어 사용 금지.
[현재 TOP3: {top3_names}]
[1위 {top1['REGION']}] 젊은층 비율 {top1['YOUNG_RATIO_PCT']}% / 방문인구 {int(top1['AVG_VISITING']):,}명 / 소비 성장률 {top1['SALES_GROWTH_PCT']}%
한국어로: 1.뜨는 이유(데이터 근거) 2.진입 업종·포지셔닝 전략 3.마케터·창업자 각각 조언"""
                elif view_mode == "🚀 앞으로 뜰 동네":
                    ai_prompt = f"""너는 상권 분석 전문가야. Snowflake ML Forecast 예측 기반 데이터야. 반드시 한국어로만 답변해. 영어 사용 금지.
[미래 TOP3: {top3_names}]
[1위 {top1['REGION']}] 아파트 예측 증가율 {top1['PRED_APT_GROWTH_PCT']}% / 유동인구 예측 증가율 {top1['PRED_VISIT_GROWTH_PCT']}% / 소비 예측 증가율 {top1['PRED_CARD_GROWTH_PCT']}%
한국어로: 1.앞으로 뜰 ML 예측 근거 2.선점 업종·진입 타이밍 3.리스크·대응 전략"""
                else:
                    now_top3    = ", ".join(df_trend.sort_values("CURRENT_SCORE", ascending=False).head(3)["REGION"].tolist())
                    future_top3 = ", ".join(df_trend.sort_values("FUTURE_SCORE",  ascending=False).head(3)["REGION"].tolist())
                    ai_prompt = f"""너는 상권 분석 전문가야. Snowflake ML Forecast 예측 기반 데이터야. 반드시 한국어로만 답변해. 영어 사용 금지.
현재TOP3: {now_top3} / 미래TOP3: {future_top3}
한국어로: 1.현재·미래 동네 핵심 차이점 2.단기 창업·마케팅 적합 동네 3.중장기(1-2년) 진입 노릴 동네"""

                ai_response = call_cortex(ai_prompt)
                st.markdown(f'<div class="insight-box"><h4>🤖 Cortex AI 전망 분석</h4>{ai_response}</div>', unsafe_allow_html=True)

            except Exception as e:
                st.error(f"오류: {str(e)}")
                st.write("df_current 행수:", len(df_current) if 'df_current' in locals() else "미생성")
                st.write("df_future 행수:", len(df_future) if 'df_future' in locals() else "미생성")
                st.write("df_trend 행수:", len(df_trend) if 'df_trend' in locals() else "미생성")

# ════════════════════════════════════════════════
# 탭 2: 동네 분석 + 상권 진단 등급
# ════════════════════════════════════════════════
with tab2:
    st.subheader("🏘 동네 분석 · 상권 진단")
    st.write("동네를 선택하면 소비층 프로필, 특화 업종, 상권 등급과 구체적인 액션을 제안합니다.")
    col1, col2 = st.columns(2)
    with col1:
        gu_select = st.selectbox("구 선택", list(DISTRICT_MAP.keys()), key="tab2_gu")
    with col2:
        dong_select = st.selectbox("동 선택", DISTRICT_MAP[gu_select], key="tab2_dong")

    if st.button("상권 진단하기", key="btn_tab2"):
        with st.spinner(f"{gu_select} {dong_select} 분석 중..."):
            import time
            from concurrent.futures import ThreadPoolExecutor, as_completed

            # ──────────────────────────────────────────────────────────
            # [수정 1] 소득/자산 쿼리
            # 기존: ASSET_INCOME_INFO A JOIN POPULATION P ON LEFT(A.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
            #       WHERE P.SGG=... AND P.EMD=... → 월별 인구 행 수만큼 ASSET 행이 곱해져 뻥튀기
            # 수정: T_REGION CTE로 해당 동네의 REGION_CODE를 DISTINCT로 먼저 뽑고,
            #       ASSET 테이블을 REGION_CODE 기준으로만 JOIN → 월별 집계 행 수 정상화
            # ──────────────────────────────────────────────────────────
            query_asset = f"""
            WITH T_REGION AS (
                SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE
                FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
                WHERE SGG = '{gu_select}'
                AND EMD = '{dong_select}'
            )
            SELECT
                AVG(A.AVERAGE_INCOME) / 10000 AS AVG_INCOME_EOKWON,
                AVG(A.RATE_HIGHEND) AS RATE_HIGHEND,
                AVG(A.AVERAGE_SCORE) AS AVG_CREDIT_SCORE,
                AVG(A.RATE_MODEL_GROUP_LARGE_COMPANY_EMPLOYEE) AS RATE_LARGE_CO,
                AVG(A.RATE_MODEL_GROUP_PROFESSIONAL_EMPLOYEE) AS RATE_PROFESSIONAL,
                AVG(A.RATE_MODEL_GROUP_EXECUTIVES) AS RATE_EXECUTIVES,
                AVG(A.RATE_MODEL_GROUP_GENERAL_SELF_EMPLOYED) AS RATE_SELF_EMPLOYED
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO A
            JOIN T_REGION R
                ON LEFT(A.DISTRICT_CODE, 8) = R.REGION_CODE
            WHERE A.STANDARD_YEAR_MONTH >= '202401'
            """

            # ──────────────────────────────────────────────────────────
            # [수정 2] 카드소비 쿼리
            # 기존: CARD_SALES_INFO C JOIN POPULATION P ON LEFT(C.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
            #       WHERE P.SGG=... AND P.EMD=... → 인구 테이블 월별 행 수만큼 카드 행이 곱해져 뻥튀기
            # 수정: T_REGION CTE로 DISTINCT REGION_CODE를 먼저 추출 후
            #       CARD 테이블을 REGION_CODE 기준으로만 JOIN → 월별 집계 행 수 정상화
            # ──────────────────────────────────────────────────────────
            query_card = f"""
            WITH T_REGION AS (
                SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE
                FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
                WHERE SGG = '{gu_select}'
                AND EMD = '{dong_select}'
            ),
            T_DONG AS (
                SELECT AVG(C.TOTAL_SALES) AS AVG_TOTAL_SALES,
                       AVG(C.FOOD_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_FOOD,
                       AVG(C.COFFEE_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_COFFEE,
                       AVG(C.BEAUTY_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_BEAUTY,
                       AVG(C.CLOTHING_ACCESSORIES_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_CLOTHING,
                       AVG(C.ENTERTAINMENT_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_ENTERTAINMENT,
                       AVG(C.EDUCATION_ACADEMY_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_EDUCATION,
                       AVG(C.MEDICAL_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_MEDICAL,
                       AVG(C.SPORTS_CULTURE_LEISURE_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_SPORTS,
                       AVG(C.DEPARTMENT_STORE_SALES)/NULLIF(AVG(C.TOTAL_SALES),0)*100 AS RATIO_DEPT
                FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C
                JOIN T_REGION R
                    ON LEFT(C.DISTRICT_CODE, 8) = R.REGION_CODE
                WHERE C.STANDARD_YEAR_MONTH >= '202401'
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
                WHERE STANDARD_YEAR_MONTH >= '202401'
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
            """

            # 인구, 아파트시세, 유동인구, 상권점수 쿼리는 원래부터 뻥튀기 없는 구조 (변경 없음)
            query_pop = f"""
            SELECT AVG(TOTAL) AS AVG_TOTAL, AVG(AGE_20S) AS AVG_20S, AVG(AGE_30S) AS AVG_30S,
                   AVG(AGE_40S) AS AVG_40S, AVG(AGE_50S) AS AVG_50S, AVG(AGE_60S) AS AVG_60S,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN AGE_20S+AGE_30S ELSE NULL END) AS RECENT_YOUNG,
                   AVG(CASE WHEN YYYYMMDD<'2024-01-01' THEN AGE_20S+AGE_30S ELSE NULL END) AS PAST_YOUNG
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
            WHERE SGG='{gu_select}' AND EMD='{dong_select}'
            """

            query_apt = f"""
            SELECT AVG(MEME_PRICE_PER_SUPPLY_PYEONG) AS AVG_MEME_PRICE,
                   AVG(JEONSE_PRICE_PER_SUPPLY_PYEONG) AS AVG_JEONSE_PRICE
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_APT_RICHGO_MARKET_PRICE_M_H
            WHERE SGG='{gu_select}' AND EMD='{dong_select}' AND YYYYMMDD>='2024-01-01'
            """

            # ──────────────────────────────────────────────────────────
            # [수정 3] 유동인구 쿼리
            # 기존: FLOATING_POPULATION_INFO F JOIN POPULATION P ON LEFT(F.DISTRICT_CODE,8)=LEFT(P.BJD_CODE,8)
            #       WHERE P.SGG=... AND P.EMD=... → 인구 테이블 월별 행 수만큼 유동인구 행이 곱해져 뻥튀기
            # 수정: T_REGION CTE로 DISTINCT REGION_CODE 먼저 추출 후
            #       FLOATING 테이블을 REGION_CODE 기준으로만 JOIN → 월별 집계 행 수 정상화
            # ──────────────────────────────────────────────────────────
            query_float = f"""
            WITH T_REGION AS (
                SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE
                FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
                WHERE SGG = '{gu_select}'
                AND EMD = '{dong_select}'
            )
            SELECT AVG(F.VISITING_POPULATION) AS AVG_VISITING,
                   AVG(F.RESIDENTIAL_POPULATION) AS AVG_RESIDENTIAL,
                   AVG(F.WORKING_POPULATION) AS AVG_WORKING
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F
            JOIN T_REGION R
                ON LEFT(F.DISTRICT_CODE, 8) = R.REGION_CODE
            WHERE F.STANDARD_YEAR_MONTH >= '202401'
            """

            query_score = f"""
            WITH T_ALL AS (
                SELECT LEFT(P.BJD_CODE,8) AS REGION_CODE,
                       P.SGG||' '||P.EMD AS REGION,
                       AVG(F.VISITING_POPULATION) AS AVG_VISITING,
                       AVG(C.TOTAL_SALES) AS AVG_TOTAL_SALES,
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
                    (AVG_VISITING/NULLIF(M.MAX_VISITING,0))*30 + (AVG_TOTAL_SALES/NULLIF(M.MAX_SALES,0))*30 +
                    (RATE_HIGHEND/NULLIF(M.MAX_HIGHEND,0))*20 + (YOUNG_RATIO/NULLIF(M.MAX_YOUNG,0))*20, 2) AS TOTAL_SCORE
                FROM T_ALL, T_MAX M
            ),
            T_RANKED AS (
                SELECT *, RANK() OVER (ORDER BY TOTAL_SCORE DESC) AS SCORE_RANK, COUNT(*) OVER() AS TOTAL_COUNT FROM T_SCORE
            )
            SELECT TOTAL_SCORE, SCORE_RANK, TOTAL_COUNT FROM T_RANKED WHERE REGION='{gu_select} {dong_select}'
            """

            try:
                def run_query(args):
                    name, query = args
                    return name, session.sql(query).to_pandas()

                queries = {
                    "asset": query_asset, "card": query_card, "pop": query_pop,
                    "apt": query_apt, "float": query_float, "score": query_score,
                }

                start_time = time.time()
                results = {}
                with ThreadPoolExecutor(max_workers=6) as executor:
                    futures = {executor.submit(run_query, (name, q)): name for name, q in queries.items()}
                    for future in as_completed(futures):
                        name, df = future.result()
                        results[name] = df
                elapsed = round(time.time() - start_time, 2)

                df_asset = results["asset"]
                df_card  = results["card"]
                df_pop   = results["pop"]
                df_apt   = results["apt"]
                df_float = results["float"]
                df_score = results["score"]

                st.markdown(f"### 📊 {gu_select} {dong_select} 상권 진단 결과")
                st.caption(f"⚡ 6개 쿼리 병렬 실행 완료 · 응답시간 {elapsed}초")

                avg_income   = round(df_asset.iloc[0]['AVG_INCOME_EOKWON'], 1) if not df_asset.empty else 0
                rate_highend = round(df_asset.iloc[0]['RATE_HIGHEND'], 1) if not df_asset.empty else 0
                avg_visiting = int(df_float.iloc[0]['AVG_VISITING']) if not df_float.empty else 0

                if not df_score.empty:
                    total_score  = df_score.iloc[0]['TOTAL_SCORE']
                    rank_val     = int(df_score.iloc[0]['SCORE_RANK'])
                    total_count  = int(df_score.iloc[0]['TOTAL_COUNT'])
                    grade, grade_label, grade_class = get_grade(total_score)
                    col_g, col_r, col_s = st.columns([2,3,3])
                    with col_g:
                        st.markdown(f'<div class="{grade_class}">등급 {grade}<br><small style="font-size:0.9rem">{grade_label}</small></div>', unsafe_allow_html=True)
                    with col_r:
                        st.metric("전체 순위", f"{rank_val}위 / {total_count}개 동네")
                    with col_s:
                        st.metric("종합 상권 점수", f"{total_score}점 / 100점")
                    st.divider()
                else:
                    grade, grade_label, grade_class = "C", "📌 보통 상권", "grade-C"
                    total_score = 0

                st.markdown('<div class="section-gap"></div>', unsafe_allow_html=True)
                c1, c2, c3, c4 = st.columns(4)
                with c1: st.metric("평균 연소득", f"{avg_income}억원")
                with c2: st.metric("고소득 비율", f"{rate_highend}%")
                with c3: st.metric("월 방문인구", f"{avg_visiting:,}명")
                with c4:
                    import math
                    avg_meme_raw = df_apt.iloc[0]['AVG_MEME_PRICE'] if not df_apt.empty else None
                    if avg_meme_raw and not math.isnan(float(avg_meme_raw)):
                        avg_meme = round(avg_meme_raw, 0)
                        st.metric("평당 매매가", f"{avg_meme:,.0f}만원")
                    else:
                        avg_meme = None
                        st.metric("평당 매매가", "데이터 없음")

                st.divider()
                st.markdown("#### 🏷 소비층 프로필")
                tags_html = ""
                if not df_asset.empty:
                    income      = df_asset.iloc[0]['AVG_INCOME_EOKWON']
                    highend     = df_asset.iloc[0]['RATE_HIGHEND']
                    large_co    = df_asset.iloc[0]['RATE_LARGE_CO']
                    professional= df_asset.iloc[0]['RATE_PROFESSIONAL']
                    exec_rate   = df_asset.iloc[0]['RATE_EXECUTIVES']
                    self_emp    = df_asset.iloc[0]['RATE_SELF_EMPLOYED']
                    if income and income > 5.0: tags_html += '<span class="profile-tag green">💰 고소득층</span>'
                    elif income and income > 3.5: tags_html += '<span class="profile-tag">💼 중산층</span>'
                    else: tags_html += '<span class="profile-tag">👤 일반 소득층</span>'
                    if highend and highend > 20: tags_html += '<span class="profile-tag purple">👑 프리미엄 타겟</span>'
                    if large_co and large_co > 20: tags_html += '<span class="profile-tag">🏢 대기업 직장인</span>'
                    if professional and professional > 15: tags_html += '<span class="profile-tag orange">⚖️ 전문직</span>'
                    if exec_rate and exec_rate > 5: tags_html += '<span class="profile-tag red">🎯 임원/경영진</span>'
                    if self_emp and self_emp > 20: tags_html += '<span class="profile-tag">🏪 자영업자</span>'
                if not df_pop.empty:
                    total = df_pop.iloc[0]['AVG_TOTAL'] or 1
                    ages = {"20대": df_pop.iloc[0]['AVG_20S'], "30대": df_pop.iloc[0]['AVG_30S'], "40대": df_pop.iloc[0]['AVG_40S'], "50대": df_pop.iloc[0]['AVG_50S']}
                    dominant_age = max(ages, key=lambda k: ages[k] or 0)
                    tags_html += f'<span class="profile-tag">👥 {dominant_age} 주도</span>'
                st.markdown(tags_html, unsafe_allow_html=True)

                st.divider()
                st.markdown("#### 👥 인구 구성")
                young_trend_pct = 0
                if not df_pop.empty:
                    pop = df_pop.iloc[0]
                    total = pop['AVG_TOTAL'] or 1
                    recent_young = pop['RECENT_YOUNG'] or 0
                    past_young   = pop['PAST_YOUNG'] or 1
                    young_trend_pct = round((recent_young - past_young) / past_young * 100, 1)
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("20대", f"{int(pop['AVG_20S'] or 0):,}명 ({round((pop['AVG_20S'] or 0)/total*100,1)}%)")
                        st.metric("30대", f"{int(pop['AVG_30S'] or 0):,}명 ({round((pop['AVG_30S'] or 0)/total*100,1)}%)")
                    with col_b:
                        st.metric("40대", f"{int(pop['AVG_40S'] or 0):,}명 ({round((pop['AVG_40S'] or 0)/total*100,1)}%)")
                        st.metric("50대", f"{int(pop['AVG_50S'] or 0):,}명 ({round((pop['AVG_50S'] or 0)/total*100,1)}%)")
                    with col_c:
                        st.metric("전체 인구", f"{int(total):,}명")
                        trend_str = f'<span class="trend-up">▲ {young_trend_pct}% 증가</span>' if young_trend_pct > 0 else (f'<span class="trend-down">▼ {abs(young_trend_pct)}% 감소</span>' if young_trend_pct < 0 else '<span class="trend-flat">→ 변화 없음</span>')
                        st.markdown(f"**젊은층 트렌드:** {trend_str}", unsafe_allow_html=True)

                st.divider()
                st.markdown("#### 💳 소비 특화 업종 (전체 평균 대비)")
                st.caption("이 동네가 서울 3개 구 평균보다 얼마나 더/덜 소비하는지 보여줍니다")
                specialized = []
                weak = []
                young_ratio_val = 0
                if not df_card.empty:
                    card = df_card.iloc[0]
                    diff_categories = {
                        "🍽 음식": card['DIFF_FOOD'], "☕ 카페": card['DIFF_COFFEE'],
                        "💄 뷰티": card['DIFF_BEAUTY'], "👔 의류/잡화": card['DIFF_CLOTHING'],
                        "🎭 엔터테인먼트": card['DIFF_ENTERTAINMENT'], "📚 교육": card['DIFF_EDUCATION'],
                        "🏥 의료": card['DIFF_MEDICAL'], "🏬 백화점": card['DIFF_DEPT'],
                        "⚽ 스포츠/문화": card['DIFF_SPORTS'],
                    }
                    sorted_diff = sorted(diff_categories.items(), key=lambda x: x[1] or 0, reverse=True)
                    specialized = [(n,d) for n,d in sorted_diff if (d or 0) > 0][:3]
                    weak        = [(n,d) for n,d in sorted_diff if (d or 0) < 0][-3:]
                    col_sp, col_wk = st.columns(2)
                    with col_sp:
                        st.markdown("**✅ 특화 업종**")
                        for name, diff in specialized:
                            label = "🔥 강한 특화" if diff > 5 else ("⭐ 특화" if diff > 2 else "📌 약한 특화")
                            st.metric(name, f"+{diff}%p", label)
                    with col_wk:
                        st.markdown("**📉 약한 업종 (블루오션 가능)**")
                        for name, diff in weak:
                            if diff and diff < -3:
                                st.metric(name, f"{diff}%p", "💡 블루오션 가능성")
                            else:
                                st.metric(name, f"{diff}%p", "📊 평균 수준")

                if not df_pop.empty:
                    total = df_pop.iloc[0]['AVG_TOTAL'] or 1
                    young_ratio_val = round(((df_pop.iloc[0]['AVG_20S'] or 0) + (df_pop.iloc[0]['AVG_30S'] or 0)) / total * 100, 1)

                if not df_apt.empty:
                    import math
                    apt    = df_apt.iloc[0]
                    meme   = apt['AVG_MEME_PRICE']
                    jeonse = apt['AVG_JEONSE_PRICE']
                    if meme and not math.isnan(float(meme)):
                        st.divider()
                        st.markdown("#### 🏠 아파트 시세 (2024년~)")
                        col_x, col_y = st.columns(2)
                        with col_x: st.metric("평균 매매가 (평당)", f"{meme:,.0f}만원")
                        with col_y: st.metric("평균 전세가 (평당)", f"{jeonse:,.0f}만원" if jeonse and not math.isnan(float(jeonse)) else "데이터 없음")
                    else:
                        st.divider()
                        st.markdown("#### 🏠 아파트 시세")
                        st.info("이 동네는 아파트 시세 데이터가 없습니다. (아파트 미존재 또는 데이터 미포함 지역)")

                st.divider()
                st.markdown("#### 🎯 데이터 기반 액션 추천")
                st.caption("소비·인구·소득 데이터를 분석해 마케터·창업자에게 구체적인 액션을 제안합니다")
                actions = get_action_recommendations(avg_income, rate_highend, avg_visiting, young_ratio_val, specialized, weak, young_trend_pct)
                for action_type, box_class, action_text in actions:
                    st.markdown(f'<div class="{box_class}"><strong>{action_type}</strong> {action_text}</div>', unsafe_allow_html=True)

                st.divider()
                st.markdown("#### 🔍 데이터 이상치 탐지")
                st.caption("방문인구·소비액이 전월 대비 ±100% 이상 변동된 월을 감지합니다.")
                with st.spinner("이상치 탐지 중..."):
                    anomalies, df_anomaly = detect_anomalies(gu_select, dong_select)
                if anomalies:
                    for severity, msg in anomalies:
                        box_cls = "anomaly-box critical" if severity == "critical" else "anomaly-box"
                        st.markdown(f'<div class="{box_cls}">{msg}</div>', unsafe_allow_html=True)
                else:
                    st.success("✅ 최근 12개월 내 이상치가 감지되지 않았습니다. 데이터가 안정적입니다.")

                if df_anomaly is not None and not df_anomaly.empty:
                    with st.expander("📊 월별 변동률 상세 보기"):
                        st.dataframe(
                            df_anomaly.rename(columns={
                                "STANDARD_YEAR_MONTH": "기준월",
                                "VISITING_CHANGE_PCT": "방문인구 전월 대비(%)",
                                "SALES_CHANGE_PCT": "소비액 전월 대비(%)"
                            }),
                            use_container_width=True, hide_index=True
                        )

                st.divider()
                st.markdown("#### 🤖 Cortex AI 심층 분석")
                specialized_text = ", ".join([f"{n}(+{d}%p)" for n,d in specialized]) if specialized else "없음"
                weak_text        = ", ".join([f"{n}({d}%p)" for n,d in weak]) if weak else "없음"
                anomaly_text     = f"{len(anomalies)}건 감지" if anomalies else "이상치 없음"
                ai_prompt = f"""
너는 상권 분석 전문가야. 아래 실제 데이터를 기반으로 마케터와 창업자에게 구체적인 조언을 줘.

[{gu_select} {dong_select}]
- 상권 등급: {grade_label}
- 평균 연소득: {avg_income}억원 / 고소득 비율: {rate_highend}%
- 월 방문인구: {avg_visiting:,}명
- 특화 업종: {specialized_text}
- 약한 업종: {weak_text}
- 젊은층 트렌드: {young_trend_pct}%
- 데이터 이상치: {anomaly_text}

다음 3가지를 한국어로 간결하고 구체적으로 답변해줘. 반드시 데이터 수치를 근거로 포함할 것:
1. 지금 당장 시작하면 좋을 업종과 이유
2. 마케터라면 어떤 채널과 메시지로 공략해야 하는지
3. 창업자가 주의해야 할 리스크 1가지와 대응 전략
"""
                ai_response = call_cortex(ai_prompt)
                st.markdown(f'<div class="insight-box"><h4>🤖 Cortex AI 분석</h4>{ai_response}</div>', unsafe_allow_html=True)

            except Exception as e:
                st.error(f"오류: {str(e)}")


# ════════════════════════════════════════════════
# 탭 3: 동네 비교 분석
# ════════════════════════════════════════════════
with tab3:
    st.subheader("⚖️ 동네 비교 분석")
    st.write("두 동네를 나란히 비교해 어떤 동네가 내 업종·타겟에 더 적합한지 확인합니다.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**🅐 동네**")
        gu_a   = st.selectbox("구 선택", list(DISTRICT_MAP.keys()), key="cmp_gu_a")
        dong_a = st.selectbox("동 선택", DISTRICT_MAP[gu_a], key="cmp_dong_a")
    with col_b:
        st.markdown("**🅑 동네**")
        gu_b   = st.selectbox("구 선택", list(DISTRICT_MAP.keys()), key="cmp_gu_b", index=1)
        dong_b = st.selectbox("동 선택", DISTRICT_MAP[gu_b], key="cmp_dong_b")

    if st.button("비교 분석하기", key="btn_tab3"):
        if gu_a == gu_b and dong_a == dong_b:
            st.warning("서로 다른 동네를 선택해주세요.")
        else:
            with st.spinner(f"{gu_a} {dong_a} vs {gu_b} {dong_b} 비교 분석 중..."):
                import time
                from concurrent.futures import ThreadPoolExecutor, as_completed

                def build_queries(gu, dong):
                    # ──────────────────────────────────────────────────
                    # [수정 4] 비교 탭 쿼리 전체
                    # 기존: 각 쿼리에서 ASSET/CARD/FLOAT을 POPULATION과 직접 JOIN
                    #       → 인구 테이블 월별 행 수만큼 곱해져 뻥튀기
                    # 수정: 모든 쿼리에 T_REGION CTE(DISTINCT REGION_CODE) 적용
                    #       ASSET/CARD/FLOAT은 T_REGION과만 JOIN
                    # ──────────────────────────────────────────────────
                    cte_region = f"""
                    WITH T_REGION AS (
                        SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE
                        FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
                        WHERE SGG = '{gu}' AND EMD = '{dong}'
                    )
                    """

                    q_asset = cte_region + f"""
                    SELECT AVG(A.AVERAGE_INCOME)/10000 AS AVG_INCOME,
                           AVG(A.RATE_HIGHEND) AS RATE_HIGHEND,
                           AVG(A.RATE_MODEL_GROUP_LARGE_COMPANY_EMPLOYEE) AS RATE_LARGE_CO,
                           AVG(A.RATE_MODEL_GROUP_PROFESSIONAL_EMPLOYEE) AS RATE_PROFESSIONAL
                    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO A
                    JOIN T_REGION R ON LEFT(A.DISTRICT_CODE, 8) = R.REGION_CODE
                    WHERE A.STANDARD_YEAR_MONTH >= '202401'
                    """

                    q_float = cte_region + f"""
                    SELECT AVG(F.VISITING_POPULATION) AS AVG_VISITING,
                           AVG(F.WORKING_POPULATION) AS AVG_WORKING
                    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO F
                    JOIN T_REGION R ON LEFT(F.DISTRICT_CODE, 8) = R.REGION_CODE
                    WHERE F.STANDARD_YEAR_MONTH >= '202401'
                    """

                    q_card = cte_region + f"""
                    SELECT AVG(C.TOTAL_SALES) AS AVG_SALES,
                           AVG(C.FOOD_SALES) AS FOOD,
                           AVG(C.COFFEE_SALES) AS COFFEE,
                           AVG(C.BEAUTY_SALES) AS BEAUTY,
                           AVG(C.CLOTHING_ACCESSORIES_SALES) AS CLOTHING,
                           AVG(C.MEDICAL_SALES) AS MEDICAL
                    FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO C
                    JOIN T_REGION R ON LEFT(C.DISTRICT_CODE, 8) = R.REGION_CODE
                    WHERE C.STANDARD_YEAR_MONTH >= '202401'
                    """

                    # 인구·아파트 쿼리는 원래부터 뻥튀기 없음 (변경 없음)
                    q_pop = f"""
                    SELECT AVG(TOTAL) AS AVG_TOTAL, AVG(AGE_20S) AS AVG_20S, AVG(AGE_30S) AS AVG_30S,
                           AVG(AGE_40S) AS AVG_40S, AVG(AGE_50S) AS AVG_50S
                    FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
                    WHERE SGG = '{gu}' AND EMD = '{dong}'
                    """

                    q_apt = f"""
                    SELECT AVG(MEME_PRICE_PER_SUPPLY_PYEONG) AS AVG_MEME
                    FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_APT_RICHGO_MARKET_PRICE_M_H
                    WHERE SGG = '{gu}' AND EMD = '{dong}' AND YYYYMMDD >= '2024-01-01'
                    """

                    return {"asset": q_asset, "float": q_float, "pop": q_pop, "card": q_card, "apt": q_apt}

                def run_query(args):
                    name, query = args
                    return name, session.sql(query).to_pandas()

                queries_a  = {f"a_{k}": v for k, v in build_queries(gu_a, dong_a).items()}
                queries_b  = {f"b_{k}": v for k, v in build_queries(gu_b, dong_b).items()}
                all_queries = {**queries_a, **queries_b}

                start_time = time.time()
                results = {}
                with ThreadPoolExecutor(max_workers=10) as executor:
                    futures = {executor.submit(run_query, (name, q)): name for name, q in all_queries.items()}
                    for future in as_completed(futures):
                        name, df = future.result()
                        results[name] = df
                elapsed = round(time.time() - start_time, 2)

                def safe(df, col, default=0):
                    try:
                        v = df.iloc[0][col]
                        return float(v) if v is not None else default
                    except:
                        return default

                import math

                a = {
                    "income":       round(safe(results["a_asset"], "AVG_INCOME"), 2),
                    "highend":      round(safe(results["a_asset"], "RATE_HIGHEND"), 1),
                    "large_co":     round(safe(results["a_asset"], "RATE_LARGE_CO"), 1),
                    "visiting":     int(safe(results["a_float"], "AVG_VISITING")),
                    "working":      int(safe(results["a_float"], "AVG_WORKING")),
                    "total_pop":    int(safe(results["a_pop"], "AVG_TOTAL")),
                    "young":        round(safe(results["a_pop"], "AVG_20S") + safe(results["a_pop"], "AVG_30S"), 0),
                    "sales":        int(safe(results["a_card"], "AVG_SALES")),
                    "food_ratio":   round(safe(results["a_card"], "FOOD") / max(safe(results["a_card"], "AVG_SALES"), 1) * 100, 1),
                    "beauty_ratio": round(safe(results["a_card"], "BEAUTY") / max(safe(results["a_card"], "AVG_SALES"), 1) * 100, 1),
                    "meme":         round(safe(results["a_apt"], "AVG_MEME"), 0),
                }
                b = {
                    "income":       round(safe(results["b_asset"], "AVG_INCOME"), 2),
                    "highend":      round(safe(results["b_asset"], "RATE_HIGHEND"), 1),
                    "large_co":     round(safe(results["b_asset"], "RATE_LARGE_CO"), 1),
                    "visiting":     int(safe(results["b_float"], "AVG_VISITING")),
                    "working":      int(safe(results["b_float"], "AVG_WORKING")),
                    "total_pop":    int(safe(results["b_pop"], "AVG_TOTAL")),
                    "young":        round(safe(results["b_pop"], "AVG_20S") + safe(results["b_pop"], "AVG_30S"), 0),
                    "sales":        int(safe(results["b_card"], "AVG_SALES")),
                    "food_ratio":   round(safe(results["b_card"], "FOOD") / max(safe(results["b_card"], "AVG_SALES"), 1) * 100, 1),
                    "beauty_ratio": round(safe(results["b_card"], "BEAUTY") / max(safe(results["b_card"], "AVG_SALES"), 1) * 100, 1),
                    "meme":         round(safe(results["b_apt"], "AVG_MEME"), 0),
                }

                st.markdown(f"### ⚖️ {gu_a} {dong_a} vs {gu_b} {dong_b}")
                st.caption(f"⚡ 10개 쿼리 병렬 실행 완료 · 응답시간 {elapsed}초")

                def cmp_badge(va, vb, higher_is_better=True):
                    if va == vb: return "compare-tie", "compare-tie"
                    if higher_is_better:
                        return ("compare-win", "compare-lose") if va > vb else ("compare-lose", "compare-win")
                    else:
                        return ("compare-win", "compare-lose") if va < vb else ("compare-lose", "compare-win")

                metrics = [
                    ("평균 연소득",       f"{a['income']}억원",        f"{b['income']}억원",        a['income'],    b['income'],    True),
                    ("고소득 비율",       f"{a['highend']}%",          f"{b['highend']}%",          a['highend'],   b['highend'],   True),
                    ("대기업 직장인 비율",f"{a['large_co']}%",         f"{b['large_co']}%",         a['large_co'],  b['large_co'],  True),
                    ("월 방문인구",       f"{a['visiting']:,}명",      f"{b['visiting']:,}명",      a['visiting'],  b['visiting'],  True),
                    ("직장인구",          f"{a['working']:,}명",       f"{b['working']:,}명",       a['working'],   b['working'],   True),
                    ("전체 인구",         f"{a['total_pop']:,}명",     f"{b['total_pop']:,}명",     a['total_pop'], b['total_pop'], True),
                    ("20-30대 인구",      f"{int(a['young']):,}명",    f"{int(b['young']):,}명",    a['young'],     b['young'],     True),
                    ("월 소비액",         f"{a['sales']:,}원",         f"{b['sales']:,}원",         a['sales'],     b['sales'],     True),
                    ("음식 소비 비율",    f"{a['food_ratio']}%",       f"{b['food_ratio']}%",       a['food_ratio'],b['food_ratio'],True),
                    ("뷰티 소비 비율",    f"{a['beauty_ratio']}%",     f"{b['beauty_ratio']}%",     a['beauty_ratio'],b['beauty_ratio'],True),
                    ("평당 매매가",
                     f"{a['meme']:,.0f}만원" if a['meme'] > 0 else "없음",
                     f"{b['meme']:,.0f}만원" if b['meme'] > 0 else "없음",
                     a['meme'], b['meme'], False),
                ]

                col_m, col_va, col_vb = st.columns([3, 2, 2])
                with col_m:  st.markdown(f"**지표**")
                with col_va: st.markdown(f"**🅐 {dong_a}**")
                with col_vb: st.markdown(f"**🅑 {dong_b}**")
                st.divider()

                a_wins = b_wins = 0
                for label, va_str, vb_str, va_num, vb_num, hib in metrics:
                    cls_a, cls_b = cmp_badge(va_num, vb_num, hib)
                    if cls_a == "compare-win": a_wins += 1
                    if cls_b == "compare-win": b_wins += 1
                    col_m, col_va, col_vb = st.columns([3, 2, 2])
                    with col_m:  st.markdown(f"**{label}**")
                    with col_va: st.markdown(f'<span class="{cls_a}">{va_str}</span>', unsafe_allow_html=True)
                    with col_vb: st.markdown(f'<span class="{cls_b}">{vb_str}</span>', unsafe_allow_html=True)

                st.divider()
                st.markdown("#### 🏆 종합 판정")
                col_j1, col_j2, col_j3 = st.columns(3)
                with col_j1: st.metric(f"🅐 {dong_a} 우위 항목", f"{a_wins}개")
                with col_j2: st.metric(f"🅑 {dong_b} 우위 항목", f"{b_wins}개")
                with col_j3:
                    if a_wins > b_wins:   st.metric("종합 우위", f"🅐 {dong_a}")
                    elif b_wins > a_wins: st.metric("종합 우위", f"🅑 {dong_b}")
                    else:                 st.metric("종합 우위", "동점")

                st.divider()
                st.markdown("#### 🤖 Cortex AI 비교 분석")
                ai_prompt = f"""
너는 상권 분석 전문가야. 두 동네를 비교해서 구체적인 조언을 줘.

[🅐 {gu_a} {dong_a}]
- 평균 소득: {a['income']}억원 / 고소득 비율: {a['highend']}% / 방문인구: {a['visiting']:,}명
- 20-30대: {int(a['young']):,}명 / 월 소비액: {a['sales']:,}원

[🅑 {gu_b} {dong_b}]
- 평균 소득: {b['income']}억원 / 고소득 비율: {b['highend']}% / 방문인구: {b['visiting']:,}명
- 20-30대: {int(b['young']):,}명 / 월 소비액: {b['sales']:,}원

다음을 한국어로 구체적으로 답변해줘:
1. 두 동네의 핵심 차이점 (데이터 수치 근거 포함)
2. F&B 창업 시 어느 동네가 더 유리한지와 이유
3. 마케터라면 각 동네에 어떤 다른 전략을 써야 하는지
"""
                ai_response = call_cortex(ai_prompt)
                st.markdown(f'<div class="insight-box"><h4>🤖 Cortex AI 비교 분석</h4>{ai_response}</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════
# 탭 4: 타겟 기반 동네 추천
# ════════════════════════════════════════════════
with tab4:
    st.subheader("🎯 타겟 기반 동네 추천")
    st.write("타겟 고객층과 관심 업종을 선택하면 가장 적합한 동네 TOP 10을 추천합니다.")
    col1, col2, col3 = st.columns(3)
    with col1: age_target    = st.selectbox("타겟 연령대", ["20대","30대","40대","50대 이상"], key="tab4_age")
    with col2: income_target = st.selectbox("소득 수준", ["고소득","중소득","관계없음"], key="tab4_income")
    with col3: business_type = st.selectbox("관심 업종", ["🍽 F&B","🛍 라이프스타일","🏪 서비스/교육"], key="tab4_biz")

    if st.button("동네 추천받기", key="btn_tab4"):
        age_col_map = {"20대":"AGE_20S","30대":"AGE_30S","40대":"AGE_40S","50대 이상":"AGE_50S+AGE_60S+AGE_OVER70"}
        age_col      = age_col_map[age_target]
        income_filter = {"고소득":"AND A.RATE_HIGHEND>=20","중소득":"AND A.RATE_HIGHEND<20","관계없음":""}[income_target]
        if "F&B" in business_type:          category_sales, category_name = "COFFEE_SALES+FOOD_SALES", "F&B"
        elif "라이프스타일" in business_type: category_sales, category_name = "CLOTHING_ACCESSORIES_SALES+BEAUTY_SALES+SPORTS_CULTURE_LEISURE_SALES", "라이프스타일"
        else:                                category_sales, category_name = "SMALL_RETAIL_STORE_SALES+EDUCATION_ACADEMY_SALES+MEDICAL_SALES", "서비스/교육"

        # 탭 4 쿼리는 이미 REGION_CODE 기준으로 각 테이블을 독립 집계 후 JOIN하는 구조로
        # 원래부터 뻥튀기가 없음 (변경 없음)
        query = f"""
        WITH T_CARD AS (
            SELECT LEFT(DISTRICT_CODE,8) AS REGION_CODE, AVG(TOTAL_SALES) AS AVG_TOTAL_SALES,
                   AVG({category_sales}) AS AVG_CATEGORY_SALES
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.CARD_SALES_INFO
            WHERE STANDARD_YEAR_MONTH>='202401' GROUP BY LEFT(DISTRICT_CODE,8)
        ),
        T_FLOATING AS (
            SELECT LEFT(DISTRICT_CODE,8) AS REGION_CODE, AVG(VISITING_POPULATION) AS AVG_VISITING
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.FLOATING_POPULATION_INFO
            WHERE STANDARD_YEAR_MONTH>='202401' GROUP BY LEFT(DISTRICT_CODE,8)
            HAVING AVG(VISITING_POPULATION)>=100
        ),
        T_ASSET AS (
            SELECT LEFT(DISTRICT_CODE,8) AS REGION_CODE,
                   AVG(AVERAGE_INCOME) AS AVG_INCOME, AVG(RATE_HIGHEND) AS RATE_HIGHEND
            FROM SEOUL_DISTRICTLEVEL_DATA_FLOATING_POPULATION_CONSUMPTION_AND_ASSETS.GRANDATA.ASSET_INCOME_INFO
            WHERE STANDARD_YEAR_MONTH>='202401' GROUP BY LEFT(DISTRICT_CODE,8)
        ),
        T_POP AS (
            SELECT LEFT(BJD_CODE,8) AS REGION_CODE, SGG, EMD AS DISTRICT_NAME,
                   AVG({age_col}) AS AVG_TARGET_AGE, AVG(TOTAL) AS AVG_TOTAL_POP,
                   AVG(CASE WHEN YYYYMMDD>='2024-01-01' THEN {age_col} ELSE NULL END) AS RECENT_AGE_POP,
                   AVG(CASE WHEN YYYYMMDD<'2024-01-01' THEN {age_col} ELSE NULL END) AS PAST_AGE_POP
            FROM KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2.REGION_MOIS_POPULATION_GENDER_AGE_M_H
            GROUP BY LEFT(BJD_CODE,8), SGG, EMD
        ),
        T_BASE AS (
            SELECT P.REGION_CODE, P.SGG||' '||P.DISTRICT_NAME AS REGION,
                   F.AVG_VISITING, A.AVG_INCOME, A.RATE_HIGHEND,
                   CASE WHEN P.AVG_TOTAL_POP>0 THEN P.AVG_TARGET_AGE/P.AVG_TOTAL_POP*100 ELSE 0 END AS TARGET_AGE_RATIO,
                   CASE WHEN C.AVG_TOTAL_SALES>0 THEN C.AVG_CATEGORY_SALES/C.AVG_TOTAL_SALES*100 ELSE 0 END AS CATEGORY_RATIO,
                   CASE WHEN P.PAST_AGE_POP>0 THEN (P.RECENT_AGE_POP-P.PAST_AGE_POP)/P.PAST_AGE_POP*100 ELSE 0 END AS AGE_TREND_PCT
            FROM T_POP P JOIN T_CARD C ON P.REGION_CODE=C.REGION_CODE
            JOIN T_FLOATING F ON P.REGION_CODE=F.REGION_CODE
            JOIN T_ASSET A ON P.REGION_CODE=A.REGION_CODE
            WHERE 1=1 {income_filter}
        ),
        T_MAX AS (
            SELECT MAX(AVG_VISITING) AS MAX_VISITING, MAX(TARGET_AGE_RATIO) AS MAX_AGE_RATIO,
                   MAX(CATEGORY_RATIO) AS MAX_CAT_RATIO,
                   MAX(CASE WHEN AGE_TREND_PCT>0 THEN AGE_TREND_PCT END) AS MAX_TREND FROM T_BASE
        ),
        T_SCORE AS (
            SELECT B.*,
                   ROUND((B.AVG_VISITING/NULLIF(M.MAX_VISITING,0))*25,2) AS SCORE_FLOATING,
                   ROUND((B.TARGET_AGE_RATIO/NULLIF(M.MAX_AGE_RATIO,0))*25,2) AS SCORE_AGE,
                   ROUND((B.CATEGORY_RATIO/NULLIF(M.MAX_CAT_RATIO,0))*30,2) AS SCORE_CATEGORY,
                   ROUND((CASE WHEN B.AGE_TREND_PCT>0 THEN B.AGE_TREND_PCT/NULLIF(M.MAX_TREND,0) ELSE 0 END)*20,2) AS SCORE_TREND
            FROM T_BASE B, T_MAX M
        )
        SELECT REGION, ROUND(AVG_INCOME/10000,1) AS AVG_INCOME_EOKWON,
               ROUND(RATE_HIGHEND,1) AS HIGHEND_RATIO, ROUND(AVG_VISITING,0) AS AVG_VISITING,
               ROUND(TARGET_AGE_RATIO,1) AS TARGET_AGE_RATIO_PCT,
               ROUND(CATEGORY_RATIO,1) AS CATEGORY_RATIO_PCT, ROUND(AGE_TREND_PCT,1) AS AGE_TREND_PCT,
               ROUND(SCORE_FLOATING+SCORE_AGE+SCORE_CATEGORY+SCORE_TREND,2) AS TOTAL_SCORE
        FROM T_SCORE ORDER BY TOTAL_SCORE DESC LIMIT 10
        """

        with st.spinner("동네 추천 분석 중..."):
            try:
                df = session.sql(query).to_pandas()
                st.markdown(f"### 🏆 {age_target} {income_target} {category_name} 업종 추천 동네 TOP 10")
                if df.empty:
                    st.warning("조건에 맞는 동네가 없습니다. 소득 수준을 '관계없음'으로 바꿔 다시 시도해보세요.")
                else:
                    for i, row in df.iterrows():
                        rank = list(df.index).index(i) + 1
                        badge_class = "gold" if rank==1 else ("silver" if rank==2 else ("bronze" if rank==3 else ""))
                        trend       = row['AGE_TREND_PCT']
                        trend_class = "trend-up" if trend>0 else ("trend-down" if trend<0 else "trend-flat")
                        trend_str   = f"▲ {trend}%" if trend>0 else (f"▼ {abs(trend)}%" if trend<0 else "→ 변화없음")
                        grade, grade_label, _ = get_grade(row['TOTAL_SCORE'])
                        with st.container():
                            col_rank, col_info, col_score = st.columns([1,6,2])
                            with col_rank:
                                st.markdown(f'<div class="rank-badge {badge_class}">{rank}</div>', unsafe_allow_html=True)
                            with col_info:
                                st.markdown(f"""**{row['REGION']}** `등급 {grade}`
소득 {row['AVG_INCOME_EOKWON']}억 · 고소득비율 {row['HIGHEND_RATIO']}% · 방문인구 {int(row['AVG_VISITING']):,}명
{age_target} 비율 {row['TARGET_AGE_RATIO_PCT']}% · {category_name} 소비비율 {row['CATEGORY_RATIO_PCT']}% · 트렌드 <span class="{trend_class}">{trend_str}</span>""", unsafe_allow_html=True)
                            with col_score:
                                st.metric("적합도 점수", f"{row['TOTAL_SCORE']}점")
                            st.divider()

                    top       = df.iloc[0]
                    trend_val = top['AGE_TREND_PCT']
                    trend_text = f"유입 증가 +{trend_val}%" if trend_val>0 else (f"유입 감소 {trend_val}%" if trend_val<0 else "변화 없음")
                    st.divider()
                    st.markdown("#### 🤖 1위 동네 Cortex AI 분석")
                    ai_prompt = f"""
너는 상권 분석 전문가야. 아래 데이터를 기반으로 구체적인 조언을 줘.
[추천 1위: {top['REGION']}]
- 타겟: {age_target} {income_target} {category_name} 업종
- 적합도 점수: {top['TOTAL_SCORE']}점 / 평균 소득: {top['AVG_INCOME_EOKWON']}억원 / 고소득 비율: {top['HIGHEND_RATIO']}%
- 월 방문인구: {int(top['AVG_VISITING']):,}명 / {age_target} 비율: {top['TARGET_AGE_RATIO_PCT']}% / {category_name} 소비비율: {top['CATEGORY_RATIO_PCT']}%
- 인구 트렌드: {trend_text}
다음을 한국어로 구체적으로 답변해줘:
1. 이 동네가 1위인 핵심 이유 (수치 근거 포함)
2. {category_name} 창업 시 추천 포지셔닝 전략
3. 주의해야 할 리스크 1가지와 대응 방법
"""
                    ai_response = call_cortex(ai_prompt)
                    st.markdown(f'<div class="insight-box"><h4>🤖 {top["REGION"]} Cortex AI 분석</h4>{ai_response}</div>', unsafe_allow_html=True)
            except Exception as e:
                st.error(f"오류: {str(e)}")
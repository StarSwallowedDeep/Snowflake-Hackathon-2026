# 📍 서울 동네별 소비 패턴 및 인구 트렌드 기반 상권 추천 서비스

> 마케터와 창업자를 위한 데이터 기반 상권 인사이트 플랫폼  
**Snowflake AI & Data 해커톤 2026 | Team DRIBBLE**

---

## 📌 프로젝트 개요

마케터와 창업자를 위한 데이터 기반 상권 분석 서비스입니다.  
서울 서초구·영등포구·중구를 대상으로 유동인구, 카드소비, 아파트 가격, 소득/자산 데이터를 종합 분석하여 최적의 상권을 추천합니다.  
Snowflake Cortex AI를 활용한 자연어 인사이트와 ML Forecast 기반 미래 상권 예측 기능을 제공합니다.

### 프로젝트 배경

자영업 폐업 사유 1위는 **매출 부진(80% 이상)** 입니다. (출처: 중소기업중앙회)  
대부분의 창업자는 상권 선택을 여전히 **직관과 경험에 의존**하고 있으며, 소비·인구·부동산 데이터를 따로 보면 상권 가능성을 입체적으로 판단하기 어렵습니다.
 
이 서비스는 아래 3가지 문제를 해결하기 위해 만들었습니다.
 
- **단편적 데이터 한계** → 4개 데이터셋 통합 분석
- **미래 예측 부재** → Snowflake ML Forecast로 6개월 예측
- **직관 의존 입지 선정** → 데이터 기반 상권 등급 및 추천 시스템

---

## 🛠️ 기술 스택

| 항목 | 내용 |
|------|------|
| 플랫폼 | Snowflake (Snowpark, Streamlit in Snowflake) |
| AI/ML | Snowflake Cortex (`llama3.1-70b`), Snowflake ML Forecast |
| 언어 | Python, Pandas, SQL |
| 데이터 | Snowflake Marketplace 공공 데이터셋 [SPH, RICHGO] |

---

## 🏗️ 아키텍처
<img width="2867" height="1613" alt="image" src="https://github.com/user-attachments/assets/b20e5021-9799-4d00-8515-896f99bd72ee" />

---

## 🚀 주요 기능

| 탭 | 기능 |
|----|------|
| 탭 1 · 뜨는 동네 전망 | 지금/미래 뜨는 동네 실측 + ML Forecast 예측 분석 |
| 탭 2 · 동네 분석 · 상권 진단 | 동 선택 시 소득/소비/인구 종합 분석 및 상권 등급(S~D) 산출 |
| 탭 3 · 동네 비교 분석 | 두 동네를 나란히 비교, 항목별 승패 표시 |
| 탭 4 · 타겟 기반 동네 추천 | 타겟 연령대·소득·업종 입력 시 맞춤 상권 TOP 10 추천 |

> 각 탭에서 Snowflake Cortex AI (`llama3.1-70b`) 기반 자연어 인사이트를 제공합니다.

---
 
## 💡 핵심 트러블슈팅
 
### 1. ML 예측 이상치 제거 — 여의도 +217% → 18.6% 정상화
 
카드소비 데이터에서 2025년 9월 전월 대비 4배 급등 이상치 발견, ML 모델이 노이즈를 학습해 여의도 소비 예측이 +217%로 튀는 문제 발생
 
**해결:** 3σ 기반 이상치 제거 뷰(APT/FLOAT/CARD) 생성 후 재학습
 
```sql
-- 3σ 필터로 이상치 제거 후 뷰 생성
CREATE OR REPLACE VIEW HACKATHON_CARD_TIMESERIES_CLEAN AS
WITH STATS AS (
    SELECT REGION_CODE, AVG(TOTAL_SALES) AS MEAN, STDDEV(TOTAL_SALES) AS STD
    FROM HACKATHON_CARD_TIMESERIES GROUP BY REGION_CODE
)
SELECT T.REGION_CODE, T.TS, T.TOTAL_SALES
FROM HACKATHON_CARD_TIMESERIES T JOIN STATS S ON T.REGION_CODE = S.REGION_CODE
WHERE T.TOTAL_SALES BETWEEN S.MEAN - 3*S.STD AND S.MEAN + 3*S.STD;
```
 
---
 
### 2. 중복 조인 제거 — 1,000행+ → 24행으로 절감
 
GROUP BY 누락 JOIN으로 ASSET_INCOME_INFO × 인구 테이블 행 폭발 → 쿼리 실행 시간 급증 및 AVG() 집계 오류 발생
 
**해결:** WITH 절로 REGION_CODE 선집계 후 JOIN
 
```sql
-- 개선 전: GROUP BY 없음 → 행 폭발
SELECT A.AVERAGE_INCOME, A.RATE_HIGHEND ...
 
-- 개선 후: WITH + GROUP BY + DISTINCT
WITH T_REGION AS (SELECT DISTINCT LEFT(BJD_CODE, 8) AS REGION_CODE FROM ...)
SELECT AVG(A.AVERAGE_INCOME) ...
GROUP BY A.STANDARD_YEAR_MONTH  -- ~24행으로 절감
```
 
**효과:** Snowflake 크레딧 절감 + 소득/자산 지표 신뢰도 향상
 
---
 
### 3. 병렬 처리 전환 — 응답시간 84% 단축 (1.35초 → 0.21초)
 
독립적인 6개 쿼리가 순차 실행 구조로 응답시간 1.35초 소요
 
**해결:** ThreadPoolExecutor로 6개 쿼리 병렬 실행 → 6.4x 속도 향상
 
```python
from concurrent.futures import ThreadPoolExecutor, as_completed
 
with ThreadPoolExecutor() as executor:
    futures = {executor.submit(run_query, q): q for q in queries}
    for future in as_completed(futures):
        results.append(future.result())
```
 
**효과:** 응답시간 0.21초 달성, 동시 사용자 증가 시 병목 감소
 
---
 
### 4. 데이터 품질 QA 자동화 테스트 시스템 구축
 
데이터 범위·논리 정합성·중복 조인·ML 예측 신뢰도 등 **32개 항목 자동 검증** 시스템 구축
 
- FUTURE_SCORE 0~100 범위 이탈 감지
- 신뢰구간 위반 감지 (LOWER ≤ FORECAST ≤ UPPER)
- 예측 이상치 자동 감지 (±200% 초과)
 
**결과:** PASS 28 / FAIL 0 / WARN 4 → PASS율 87.5%
 
---

## 🗂️ 파일 구조

```
Snowflake_Hackathon_2026_DRIBBLE_code.zip
├── app.py           # 메인 서비스 앱 (Streamlit in Snowflake)
├── test_app.py      # 데이터 품질 QA 테스트 앱 (Streamlit in Snowflake)
├── ml_train.sql     # ML Forecast 모델 학습 SQL
└── README.md        # 프로젝트 설명
```

---

## 📊 사용 데이터

| 데이터 | 출처 |
|--------|------|
| 카드소비 정보 | `SEOUL_DISTRICTLEVEL_DATA_...GRANDATA.CARD_SALES_INFO` |
| 유동인구 정보 | `SEOUL_DISTRICTLEVEL_DATA_...GRANDATA.FLOATING_POPULATION_INFO` |
| 소득/자산 정보 | `SEOUL_DISTRICTLEVEL_DATA_...GRANDATA.ASSET_INCOME_INFO` |
| 인구/아파트 시세 | `KOREAN_POPULATION__APARTMENT_MARKET_PRICE_DATA.HACKATHON_2025Q2` |

---

## 🤖 ML 예측 모델 (`ml_train.sql`)

Snowflake ML Forecast를 활용해 **아파트 가격 / 유동인구 / 카드소비** 3개 모델을 학습하고 6개월 앞을 예측합니다.

### 실행 순서

**Step 1.** 이상치 제거 뷰 생성 (3σ 기준)
```sql
-- 아파트 가격 이상치 제거
CREATE OR REPLACE VIEW HACKATHON_APT_TIMESERIES_CLEAN AS ...

-- 유동인구 이상치 제거
CREATE OR REPLACE VIEW HACKATHON_FLOAT_TIMESERIES_CLEAN AS ...

-- 카드소비 이상치 제거
CREATE OR REPLACE VIEW HACKATHON_CARD_TIMESERIES_CLEAN AS ...
```

**Step 2.** ML Forecast 모델 학습
```sql
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST model_apt_price( ... );
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST model_visiting( ... );
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST model_card_sales( ... );
```

**Step 3.** 예측 실행 및 결과 테이블 저장
```sql
-- 각 모델별 6개월 예측 후 FORECAST_APT / FORECAST_VISITING / FORECAST_CARD 테이블에 저장
CALL model_apt_price!FORECAST(FORECASTING_PERIODS => 6, ...);
```

**Step 4.** 결과 확인
```sql
-- 카드소비 성장률 상위 10개 동네 조회
SELECT ... FROM FORECAST_CARD ... ORDER BY CARD_GROWTH_PCT DESC LIMIT 10;
```

> ⚠️ ml_train.sql은 Snowflake Worksheet에서 순서대로 실행하세요.  
> 예측 결과 테이블(FORECAST_APT, FORECAST_VISITING, FORECAST_CARD)이 생성되어야 app.py의 미래 상권 탭이 정상 동작합니다.

---

## ⚙️ 애플리케이션 실행 방법 (`app.py`)

### 사전 조건
- Snowflake 계정 및 위 데이터셋 접근 권한 필요
- `ml_train.sql` 실행 완료 후 앱 사용

### Streamlit in Snowflake 배포
1. Snowflake 콘솔 → **Streamlit** 메뉴 이동
2. `+ Streamlit App` 클릭
3. `app.py` 코드 붙여넣기 후 실행

---

## 🧪 QA 테스트 실행 방법 (`test_app.py`)

데이터 품질 및 로직 정합성을 검증하는 테스트 앱입니다.

### 실행 방법
- `test_app.py`를 별도 Streamlit 앱으로 배포 후 실행
- 구·동 선택 후 **"전체 테스트 실행"** 버튼 클릭

### 검증 항목
- 소득/자산 데이터 범위 및 중복 조인 감지
- 카드소비 논리 정합성 (diff 균형 검증)
- 유동인구 데이터 범위 검증
- ML 예측 결과 신뢰구간 정합성
- FUTURE_SCORE 범위 및 정규화 검증 등

---

## ✨ 서비스 데모
<img width="2868" height="1609" alt="image" src="https://github.com/user-attachments/assets/931cfa3d-14d7-4391-b777-f55e61f7b3e2" />

---

## 👥 팀 정보

**Team DRIBBLE** | Snowflake AI & Data 해커톤 2026  

-- ================================================
-- Step 1: 이상치 제거 뷰 3개 생성
-- ================================================

-- 아파트 가격 이상치 제거 뷰
CREATE OR REPLACE VIEW HACKATHON_APT_TIMESERIES_CLEAN AS
WITH STATS AS (
    SELECT 
        REGION_CODE,
        AVG(MEME_PRICE) AS MEAN,
        STDDEV(MEME_PRICE) AS STD
    FROM HACKATHON_APT_TIMESERIES
    GROUP BY REGION_CODE
)
SELECT T.REGION_CODE, T.TS, T.MEME_PRICE
FROM HACKATHON_APT_TIMESERIES T
JOIN STATS S ON T.REGION_CODE = S.REGION_CODE
WHERE T.MEME_PRICE BETWEEN S.MEAN - 3*S.STD AND S.MEAN + 3*S.STD;

-- 유동인구 이상치 제거 뷰
CREATE OR REPLACE VIEW HACKATHON_FLOAT_TIMESERIES_CLEAN AS
WITH STATS AS (
    SELECT 
        REGION_CODE,
        AVG(VISITING) AS MEAN,
        STDDEV(VISITING) AS STD
    FROM HACKATHON_FLOAT_TIMESERIES
    GROUP BY REGION_CODE
)
SELECT T.REGION_CODE, T.TS, T.VISITING
FROM HACKATHON_FLOAT_TIMESERIES T
JOIN STATS S ON T.REGION_CODE = S.REGION_CODE
WHERE T.VISITING BETWEEN S.MEAN - 3*S.STD AND S.MEAN + 3*S.STD;

-- 카드소비 이상치 제거 뷰
CREATE OR REPLACE VIEW HACKATHON_CARD_TIMESERIES_CLEAN AS
WITH STATS AS (
    SELECT 
        REGION_CODE,
        AVG(TOTAL_SALES) AS MEAN,
        STDDEV(TOTAL_SALES) AS STD
    FROM HACKATHON_CARD_TIMESERIES
    GROUP BY REGION_CODE
)
SELECT T.REGION_CODE, T.TS, T.TOTAL_SALES
FROM HACKATHON_CARD_TIMESERIES T
JOIN STATS S ON T.REGION_CODE = S.REGION_CODE
WHERE T.TOTAL_SALES BETWEEN S.MEAN - 3*S.STD AND S.MEAN + 3*S.STD;


-- ================================================
-- Step 2: 이상치 제거 뷰로 ML 모델 3개 학습
-- ================================================

-- 아파트 모델 학습
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST model_apt_price(
    INPUT_DATA        => SYSTEM$REFERENCE('VIEW', 'HACKATHON_APT_TIMESERIES_CLEAN'),
    SERIES_COLNAME    => 'REGION_CODE',
    TIMESTAMP_COLNAME => 'TS',
    TARGET_COLNAME    => 'MEME_PRICE'
);

-- 유동인구 모델 학습
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST model_visiting(
    INPUT_DATA        => SYSTEM$REFERENCE('VIEW', 'HACKATHON_FLOAT_TIMESERIES_CLEAN'),
    SERIES_COLNAME    => 'REGION_CODE',
    TIMESTAMP_COLNAME => 'TS',
    TARGET_COLNAME    => 'VISITING'
);

-- 카드소비 모델 학습
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST model_card_sales(
    INPUT_DATA        => SYSTEM$REFERENCE('VIEW', 'HACKATHON_CARD_TIMESERIES_CLEAN'),
    SERIES_COLNAME    => 'REGION_CODE',
    TIMESTAMP_COLNAME => 'TS',
    TARGET_COLNAME    => 'TOTAL_SALES'
);


-- ================================================
-- Step 3: 예측 실행 후 테이블 저장
-- ================================================

-- 아파트 예측
BEGIN
    CALL model_apt_price!FORECAST(
        FORECASTING_PERIODS => 6,
        CONFIG_OBJECT => {'prediction_interval': 0.95}
    );
    LET result := SQLID;
    CREATE OR REPLACE TABLE FORECAST_APT
        AS SELECT * FROM TABLE(RESULT_SCAN(:result));
END;

-- 유동인구 예측
BEGIN
    CALL model_visiting!FORECAST(
        FORECASTING_PERIODS => 6,
        CONFIG_OBJECT => {'prediction_interval': 0.95}
    );
    LET result := SQLID;
    CREATE OR REPLACE TABLE FORECAST_VISITING
        AS SELECT * FROM TABLE(RESULT_SCAN(:result));
END;

-- 카드소비 예측
BEGIN
    CALL model_card_sales!FORECAST(
        FORECASTING_PERIODS => 6,
        CONFIG_OBJECT => {'prediction_interval': 0.95}
    );
    LET result := SQLID;
    CREATE OR REPLACE TABLE FORECAST_CARD
        AS SELECT * FROM TABLE(RESULT_SCAN(:result));
END;


-- ================================================
-- Step 4: 결과 확인
-- ================================================

SELECT 
    TRIM(F.SERIES, '"') AS REGION_CODE,
    AVG(F.FORECAST) AS PRED_SALES,
    AVG(C.TOTAL_SALES) AS CURRENT_AVG,
    (AVG(F.FORECAST) - AVG(C.TOTAL_SALES)) / NULLIF(AVG(C.TOTAL_SALES), 0) * 100 AS CARD_GROWTH_PCT
FROM FORECAST_CARD F
JOIN HACKATHON_CARD_TIMESERIES C ON TRIM(F.SERIES, '"') = C.REGION_CODE
GROUP BY 1
ORDER BY CARD_GROWTH_PCT DESC
LIMIT 10;
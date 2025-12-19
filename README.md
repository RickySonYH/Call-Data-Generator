# 📞 Call Data Generator

콜센터 대화록 데이터셋 생성기 - 로컬 LLM(Ollama) 기반

## 📋 개요

이 프로젝트는 다양한 도메인(이커머스, 금융, 통신, 공공기관)의 콜센터 상담 대화록을 자동으로 생성하는 도구입니다. Ollama를 통해 로컬 LLM을 활용하여 현실적인 대화 데이터를 생성합니다.

## ✨ 주요 기능

- **다중 도메인 지원**: 이커머스, 금융권, 통신사, 공공기관
- **대화형 CLI**: 날짜 범위, 일일 생성량, 특별 이슈 설정
- **현실적인 대화**: 카테고리별 비율, 고객 유형, 해결 상태 반영
- **특별 이슈 시뮬레이션**: 시스템 장애, 화재, 파업 등 상황 반영
- **DB 친화적 출력**: JSON 형식으로 저장

## 🏗️ 프로젝트 구조

```
.
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── README.md
├── src/
│   ├── cli.py               # 대화형 CLI
│   ├── config.py            # 기본 설정
│   ├── models.py            # Pydantic 데이터 모델
│   ├── ollama_client.py     # Ollama API 클라이언트
│   ├── generator_v2.py      # 도메인 기반 생성기
│   ├── time_generator.py    # 발화 시간 생성
│   ├── main.py              # 메인 진입점
│   └── domains/             # 도메인별 설정
│       ├── base.py          # 기본 도메인 클래스
│       ├── ecommerce.py     # 이커머스
│       ├── finance.py       # 금융권
│       ├── telecom.py       # 통신사
│       └── public_service.py # 공공기관
├── data/
│   └── output/              # 생성된 데이터
└── tests/
    └── test_basic.py
```

## 🚀 시작하기

### 사전 요구사항

- Docker
- Ollama (qwen2.5:14b 모델 권장)

### Ollama 설정

```bash
# Ollama 설치 후 모델 다운로드
ollama pull qwen2.5:14b
```

### 실행 방법

#### 1. Docker 이미지 빌드

```bash
docker build -t call-data-generator .
```

#### 2. 대화형 CLI 모드 (추천)

```bash
docker run -it --rm --network host \
  -e OLLAMA_HOST=localhost -e OLLAMA_PORT=11434 \
  -v "$(pwd)/data/output:/app/data/output" \
  call-data-generator python -m src.main --mode interactive
```

#### 3. 배치 모드

```bash
docker run --rm --network host \
  -e OLLAMA_HOST=localhost -e OLLAMA_PORT=11434 \
  -v "$(pwd)/data/output:/app/data/output" \
  call-data-generator python -m src.main --mode batch \
  --domain ecommerce \
  --start-date 2025-12-01 \
  --end-date 2025-12-31 \
  --daily-count 500
```

#### 4. 테스트 모드

```bash
docker run --rm --network host \
  -e OLLAMA_HOST=localhost -e OLLAMA_PORT=11434 \
  call-data-generator python -m src.main --mode test
```

## 📋 지원 도메인

| 도메인 | ID | 주요 카테고리 |
|-------|-----|-------------|
| 이커머스 | `ecommerce` | 배송, 반품/교환, 환불, 상품품질, 주문/결제 |
| 금융권 | `finance` | 계좌관리, 카드, 대출, 이체/송금, 분실/사고 |
| 통신사 | `telecom` | 요금제, 기기, 통화/데이터, 로밍, 해지 |
| 공공기관 | `public` | 민원접수, 증명서발급, 복지안내, 세금문의 |

## 🔥 특별 이슈 코드

### 이커머스
- `logistics_fire`: 물류센터 화재
- `card_system_error`: 카드사 장애
- `courier_strike`: 택배사 파업
- `post_sale_event`: 대규모 할인행사 후

### 금융권
- `system_failure`: 전산 장애
- `rate_increase`: 금리 인상 발표
- `phishing_attack`: 대규모 보이스피싱

### 통신사
- `base_station_failure`: 기지국 장애
- `new_plan_launch`: 신규 요금제 출시
- `major_outage`: 대규모 통화 장애

### 공공기관
- `tax_season`: 연말정산 시즌
- `disaster`: 재난상황
- `election_period`: 선거 기간

## 📊 출력 데이터 형식

```json
{
  "domain": "ecommerce",
  "domain_name": "이커머스",
  "date": "2025-12-19",
  "total_count": 500,
  "category_distribution": {...},
  "conversations": [
    {
      "conversation_id": "CONV-ECO-20251219-00001",
      "call_date": "2025-12-19",
      "call_start_time": "2025-12-19T09:15:23",
      "call_end_time": "2025-12-19T09:19:45",
      "duration_seconds": 262,
      "category": "배송",
      "sub_category": "배송지연",
      "customer": {
        "customer_id": "CUST-000001",
        "customer_type": "일반",
        "name": "홍길동"
      },
      "agent": {
        "agent_id": "AGT-001",
        "name": "김상담"
      },
      "resolution_status": "resolved",
      "utterances": [...]
    }
  ]
}
```

## 📈 생성 통계

- 대화 시간: 3~5분 (180~300초)
- 발화 수: 15~30턴
- 해결 상태 비율: resolved 70%, unresolved 17%, transferred 8%, callback 5%
- 고객 유형: 일반 80%, VIP 8%, 진상 12%

## 🛠️ 기술 스택

- Python 3.11
- Ollama (qwen2.5:14b)
- Pydantic
- httpx (async HTTP client)
- Docker

## 📝 라이선스

MIT License


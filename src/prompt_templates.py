# [advice from AI] 카테고리별 프롬프트 템플릿
"""
이커머스 상담 대화 생성을 위한 프롬프트 템플릿
"""
from typing import Optional
from src.config import (
    Category, SubCategory, CustomerType, ResolutionStatus, 
    SpecialIssue, CATEGORY_SUB_MAPPING
)


# [advice from AI] 시스템 프롬프트 - 대화 생성의 기본 지침
SYSTEM_PROMPT = """당신은 이커머스 콜센터 상담 대화록을 생성하는 AI입니다.
실제 한국 이커머스 쇼핑몰의 상담 대화처럼 자연스럽고 현실적인 대화를 생성해야 합니다.

규칙:
1. 상담사는 항상 존댓말과 정중한 어조를 사용합니다.
2. 고객은 다양한 말투를 사용할 수 있습니다 (존댓말, 반말, 불만 표현 등).
3. 실제 상담처럼 인사, 본론, 마무리 구조를 갖춥니다.
4. 주문번호, 상품명, 날짜 등 구체적인 정보를 포함합니다.
5. 대화는 15~30턴 정도로 구성합니다.
6. 각 발화는 1~3문장 정도입니다.
7. 반복되는 표현이나 뻔한 대화를 피하고 다양하게 작성합니다."""


# [advice from AI] 고객 유형별 특성
CUSTOMER_TYPE_PROMPTS = {
    CustomerType.NORMAL: """
고객 특성 (일반 고객):
- 정상적인 말투 사용 (존댓말 위주)
- 합리적인 요청
- 상담사 안내에 협조적""",
    
    CustomerType.VIP: """
고객 특성 (VIP 고객):
- 정중하지만 기대치가 높음
- 상담사가 "VIP 고객님"이라고 호칭
- 빠른 처리와 특별 대우 기대
- 이전 구매 이력 언급 가능
- 상담사가 더 정중하고 신속하게 응대""",
    
    CustomerType.DIFFICULT: """
고객 특성 (불만 고객):
- 처음부터 화가 나 있거나 불만족 상태
- 반말이나 거친 표현 사용 가능 (욕설은 *로 대체)
- 과도한 보상 요구 가능
- 상담사가 침착하게 응대하며 진정시키려 노력
- 감정적인 표현 사용 ("이게 말이 됩니까?", "도대체 뭐하는 거예요?")"""
}


# [advice from AI] 상담 완료 상태별 결말
RESOLUTION_PROMPTS = {
    ResolutionStatus.RESOLVED: """
상담 결과: 완료 (resolved)
- 고객의 문제가 해결됨
- 긍정적으로 마무리
- 감사 인사와 함께 종료""",
    
    ResolutionStatus.TRANSFERRED: """
상담 결과: 전달 (transferred)
- 다른 부서/담당자에게 전달 필요
- "담당 부서로 연결해 드리겠습니다" 등의 멘트
- 완전히 끝나지 않은 상태로 종료""",
    
    ResolutionStatus.UNRESOLVED: """
상담 결과: 미완료 (unresolved)
- 문제가 해결되지 않음
- 고객이 먼저 전화를 끊거나
- 통화가 갑자기 끊기거나
- 고객이 "그냥 됐어요" 하고 끊거나
- 상담사가 해결책을 찾지 못함
- 마무리 인사 없이 끝날 수 있음""",
    
    ResolutionStatus.CALLBACK: """
상담 결과: 콜백 예약 (callback)
- 추후 연락 예정
- "확인 후 다시 연락드리겠습니다"
- 고객 연락처 확인
- 콜백 예정 시간 안내"""
}


# [advice from AI] 특별 이슈 상황 프롬프트
SPECIAL_ISSUE_PROMPTS = {
    SpecialIssue.LOGISTICS_FIRE: """
특별 상황: 물류센터 화재 발생
- 배송이 전반적으로 지연되고 있음
- 상담사가 상황 설명 필요 ("물류센터 화재로 인해...")
- 고객들이 배송 지연에 대해 많이 문의
- 정확한 배송일 안내 어려움
- 보상 안내 가능 (쿠폰, 적립금 등)""",
    
    SpecialIssue.CARD_SYSTEM_ERROR: """
특별 상황: 카드사 결제 시스템 장애
- 특정 카드사 결제 불가 또는 오류
- 이중 결제, 결제 실패 문의 급증
- 상담사가 시스템 장애 안내
- 대체 결제 수단 안내
- 자동 환불 처리 예정 안내""",
    
    SpecialIssue.COURIER_STRIKE: """
특별 상황: 택배사 파업
- 특정 택배사 배송 중단 또는 지연
- 다른 택배사로 전환 안내 가능
- 배송 일정 변경 안내
- 고객 불만이 높은 상태""",
    
    SpecialIssue.SYSTEM_MAINTENANCE: """
특별 상황: 시스템 점검
- 일부 서비스 일시 중단
- 주문/결제 오류 발생 가능
- 점검 시간 및 정상화 예정 안내
- 불편 사과""",
    
    SpecialIssue.POST_SALE_EVENT: """
특별 상황: 대규모 할인 행사 직후
- 반품/교환 문의 급증
- 충동 구매 후 취소 요청 많음
- 품질 불만 증가 (급하게 받아서 확인)
- 환불 처리 지연 가능"""
}


# [advice from AI] 카테고리별 상세 시나리오
CATEGORY_SCENARIOS = {
    Category.DELIVERY: {
        SubCategory.DELIVERY_DELAY: [
            "주문한 지 일주일이 지났는데 배송이 안 됨",
            "배송 예정일이 지났는데 아직 도착 안 함",
            "급하게 필요한데 배송이 너무 느림",
            "출고는 됐다는데 며칠째 이동 중",
        ],
        SubCategory.DELIVERY_STATUS: [
            "현재 배송 상태가 궁금함",
            "배송 조회가 안 됨",
            "배송 완료라는데 못 받음",
            "택배 기사님 연락처 문의",
        ],
        SubCategory.DELIVERY_ADDRESS_CHANGE: [
            "배송지 주소 변경 요청",
            "직장으로 배송지 변경하고 싶음",
            "이사를 해서 주소 변경 필요",
        ],
        SubCategory.DELIVERY_MISSING: [
            "배송 완료인데 물건이 없음",
            "경비실에도 없고 문 앞에도 없음",
            "택배 분실 의심",
        ],
        SubCategory.DELIVERY_DAMAGED: [
            "박스가 찌그러져서 왔음",
            "배송 중 파손된 것 같음",
            "포장이 젖어서 옴",
        ],
    },
    Category.RETURN_EXCHANGE: {
        SubCategory.RETURN_REQUEST: [
            "마음에 안 들어서 반품하고 싶음",
            "사이즈가 안 맞아서 반품",
            "색상이 화면과 달라서 반품",
            "단순 변심 반품",
        ],
        SubCategory.EXCHANGE_REQUEST: [
            "다른 사이즈로 교환하고 싶음",
            "다른 색상으로 교환 요청",
            "불량이라 새 제품으로 교환",
        ],
        SubCategory.RETURN_PICKUP: [
            "반품 수거 언제 오나요",
            "수거 기사님이 안 오심",
            "반품 접수했는데 진행이 안 됨",
        ],
        SubCategory.RETURN_STATUS: [
            "반품 처리 현황 궁금",
            "반품이 도착했는지 확인",
            "반품 후 환불은 언제",
        ],
    },
    Category.REFUND: {
        SubCategory.REFUND_REQUEST: [
            "환불 요청드립니다",
            "취소했는데 환불이 안 됨",
            "반품 완료됐는데 환불 요청",
        ],
        SubCategory.REFUND_STATUS: [
            "환불 언제 되나요",
            "환불 처리 현황",
            "카드 취소 확인",
        ],
        SubCategory.REFUND_DELAY: [
            "환불이 2주째 안 됨",
            "환불 지연 이유가 뭔가요",
            "빨리 환불해주세요",
        ],
        SubCategory.PARTIAL_REFUND: [
            "일부만 환불됨",
            "배송비가 왜 빠졌나요",
            "전액 환불 아닌 이유",
        ],
    },
    Category.QUALITY: {
        SubCategory.DEFECT: [
            "상품에 불량이 있어요",
            "새 제품인데 작동이 안 됨",
            "얼룩/오염이 있음",
            "부품이 빠져있음",
        ],
        SubCategory.WRONG_PRODUCT: [
            "주문한 것과 다른 상품이 옴",
            "색상이 다르게 옴",
            "모델이 다름",
        ],
        SubCategory.MISSING_PARTS: [
            "구성품이 빠져있음",
            "설명서가 없음",
            "부속품 누락",
        ],
        SubCategory.DIFFERENT_FROM_IMAGE: [
            "사진이랑 너무 다름",
            "품질이 기대 이하",
            "색감이 다름",
        ],
    },
    Category.ORDER_PAYMENT: {
        SubCategory.ORDER_CANCEL: [
            "주문 취소하고 싶어요",
            "실수로 주문함",
            "다른 곳에서 더 싸게 삼",
        ],
        SubCategory.PAYMENT_ERROR: [
            "결제가 안 됨",
            "결제 오류 발생",
            "이중 결제됨",
            "결제는 됐는데 주문이 안 됨",
        ],
        SubCategory.PAYMENT_CHANGE: [
            "결제 수단 변경하고 싶음",
            "카드 변경",
            "현금영수증 발행 요청",
        ],
        SubCategory.ORDER_MODIFY: [
            "주문 수량 변경",
            "옵션 변경하고 싶음",
            "주문 정보 수정",
        ],
    },
    Category.OTHER: {
        SubCategory.POINTS: [
            "적립금 사용 방법",
            "적립금이 사라졌어요",
            "적립금 유효기간",
        ],
        SubCategory.MEMBERSHIP: [
            "회원 등급 문의",
            "비밀번호 변경",
            "회원 탈퇴",
        ],
        SubCategory.COUPON: [
            "쿠폰 사용법",
            "쿠폰이 적용 안 됨",
            "쿠폰 재발급",
        ],
        SubCategory.GENERAL: [
            "재입고 문의",
            "상품 문의",
            "영업시간 문의",
        ],
    },
}


def build_conversation_prompt(
    shop_name: str,
    category: Category,
    sub_category: SubCategory,
    customer_type: CustomerType,
    resolution_status: ResolutionStatus,
    customer_name: str,
    agent_name: str,
    order_number: str,
    product_name: str,
    special_issue: Optional[SpecialIssue] = None,
    turn_count: int = 20,
) -> str:
    """
    대화 생성 프롬프트 구성
    """
    # 시나리오 선택
    scenarios = CATEGORY_SCENARIOS.get(category, {}).get(sub_category, ["일반 문의"])
    import random
    scenario = random.choice(scenarios)
    
    # 특별 이슈 프롬프트
    issue_prompt = ""
    if special_issue:
        issue_prompt = SPECIAL_ISSUE_PROMPTS.get(special_issue, "")
    
    prompt = f"""다음 조건에 맞는 이커머스 콜센터 상담 대화를 생성하세요.

## 기본 정보
- 쇼핑몰: {shop_name}
- 고객명: {customer_name}
- 상담사명: {agent_name}
- 주문번호: {order_number}
- 상품명: {product_name}

## 상담 정보
- 카테고리: {category.value}
- 세부 유형: {sub_category.value}
- 상황: {scenario}

{CUSTOMER_TYPE_PROMPTS[customer_type]}

{RESOLUTION_PROMPTS[resolution_status]}

{issue_prompt}

## 출력 형식
반드시 아래 JSON 형식으로만 응답하세요:

{{
  "utterances": [
    {{"speaker": "agent", "text": "상담사 발화 내용"}},
    {{"speaker": "customer", "text": "고객 발화 내용"}},
    ...
  ],
  "final_sentiment": "positive/neutral/negative/angry"
}}

## 요구사항
1. 발화 수: 약 {turn_count}턴 내외
2. 상담사 첫 인사로 시작
3. {resolution_status.value} 상태로 종료
4. 각 발화는 1~3문장
5. 자연스럽고 현실적인 대화
6. 반복 표현 금지
7. 구체적인 상황과 정보 포함

JSON으로만 응답하세요:"""

    return prompt


# [advice from AI] 상품명 샘플 풀
PRODUCT_SAMPLES = [
    "나이키 에어맥스 운동화 270mm",
    "삼성 갤럭시 버즈3 프로",
    "LG 스탠바이미 27인치",
    "애플 아이패드 프로 12.9",
    "다이슨 V15 무선청소기",
    "필립스 전기면도기 S9000",
    "브라운 커피머신 KF7000",
    "샤오미 공기청정기 4 Pro",
    "이케아 말름 서랍장",
    "무인양품 린넨 셔츠 L",
    "자라 울 코트 M",
    "나이키 드라이핏 티셔츠",
    "아디다스 트레이닝 바지",
    "MLB 볼캡 NY",
    "구찌 GG 마몬트 백",
    "루이비통 네버풀 MM",
    "애플 맥북 프로 14",
    "소니 WH-1000XM5 헤드폰",
    "보스 사운드바 700",
    "캐논 EOS R6 Mark II",
    "오뚜기 진라면 멀티팩",
    "농심 신라면 블랙",
    "비비고 왕교자 1kg",
    "풀무원 두부 300g",
    "매일유업 바리스타룰스 1L",
    "스타벅스 원두 1kg",
    "코카콜라 제로 500ml 24개",
    "삼다수 2L 12병",
    "질레트 면도기 세트",
    "도브 바디워시 1L",
    "려 샴푸 950ml",
    "설화수 자음생 세럼",
    "SK-II 피테라 에센스",
    "에스티로더 갈색병 세럼",
    "맥 립스틱 러시안레드",
    "톰포드 향수 50ml",
    "조말론 우드세이지 100ml",
    "레고 스타워즈 세트",
    "반다이 건담 RG",
    "플레이스테이션5 디스크 에디션",
]


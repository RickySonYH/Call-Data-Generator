# [advice from AI] 이커머스 도메인 설정
"""
이커머스 콜센터 도메인 - 배송, 반품, 환불, 상품 품질 등
"""
from typing import List
from src.domains.base import (
    BaseDomain, DomainRegistry, CategoryInfo, 
    SpecialIssueInfo, CustomerTypeInfo
)


@DomainRegistry.register
class EcommerceDomain(BaseDomain):
    """이커머스 도메인"""
    
    @property
    def domain_id(self) -> str:
        return "ecommerce"
    
    @property
    def domain_name(self) -> str:
        return "이커머스"
    
    @property
    def company_name(self) -> str:
        return "스마트몰"
    
    @property
    def greeting_template(self) -> str:
        return "안녕하세요, {company_name} 고객센터 {agent_name} 상담사입니다. 무엇을 도와드릴까요?"
    
    def get_categories(self) -> List[CategoryInfo]:
        return [
            CategoryInfo(
                name="배송",
                sub_categories=["배송지연", "배송현황조회", "배송지변경", "미배송", "배송중파손"],
                scenarios=[
                    "주문한 지 일주일이 지났는데 배송이 안 됨",
                    "배송 예정일이 지났는데 아직 도착 안 함",
                    "급하게 필요한데 배송이 너무 느림",
                    "출고는 됐다는데 며칠째 이동 중",
                    "현재 배송 상태가 궁금함",
                    "배송 조회가 안 됨",
                    "배송 완료라는데 못 받음",
                    "택배 기사님 연락처 문의",
                    "배송지 주소 변경 요청",
                    "박스가 찌그러져서 왔음",
                ],
                ratio=0.35
            ),
            CategoryInfo(
                name="반품/교환",
                sub_categories=["반품요청", "교환요청", "반품수거", "반품현황"],
                scenarios=[
                    "마음에 안 들어서 반품하고 싶음",
                    "사이즈가 안 맞아서 반품",
                    "색상이 화면과 달라서 반품",
                    "다른 사이즈로 교환하고 싶음",
                    "불량이라 새 제품으로 교환",
                    "반품 수거 언제 오나요",
                    "반품 처리 현황 궁금",
                ],
                ratio=0.25
            ),
            CategoryInfo(
                name="환불",
                sub_categories=["환불요청", "환불현황", "환불지연", "부분환불"],
                scenarios=[
                    "환불 요청드립니다",
                    "취소했는데 환불이 안 됨",
                    "환불 언제 되나요",
                    "환불이 2주째 안 됨",
                    "일부만 환불됨",
                    "배송비가 왜 빠졌나요",
                ],
                ratio=0.15
            ),
            CategoryInfo(
                name="상품품질",
                sub_categories=["제품불량", "오배송", "구성품누락", "상품상이"],
                scenarios=[
                    "상품에 불량이 있어요",
                    "새 제품인데 작동이 안 됨",
                    "주문한 것과 다른 상품이 옴",
                    "구성품이 빠져있음",
                    "사진이랑 너무 다름",
                ],
                ratio=0.10
            ),
            CategoryInfo(
                name="주문/결제",
                sub_categories=["주문취소", "결제오류", "결제수단변경", "주문수정"],
                scenarios=[
                    "주문 취소하고 싶어요",
                    "결제가 안 됨",
                    "이중 결제됨",
                    "결제 수단 변경하고 싶음",
                    "주문 수량 변경",
                ],
                ratio=0.10
            ),
            CategoryInfo(
                name="기타",
                sub_categories=["적립금문의", "회원정보", "쿠폰문의", "일반문의"],
                scenarios=[
                    "적립금 사용 방법",
                    "적립금이 사라졌어요",
                    "회원 등급 문의",
                    "쿠폰 사용법",
                    "재입고 문의",
                ],
                ratio=0.05
            ),
        ]
    
    def get_special_issues(self) -> List[SpecialIssueInfo]:
        return [
            SpecialIssueInfo(
                name="물류센터 화재",
                code="logistics_fire",
                description="물류센터 화재로 인해 배송이 전반적으로 지연됨",
                affected_categories=["배송"],
                ratio_changes={
                    "배송": 0.60,
                    "반품/교환": 0.15,
                    "환불": 0.10,
                    "상품품질": 0.05,
                    "주문/결제": 0.05,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="카드사 장애",
                code="card_system_error",
                description="특정 카드사 결제 시스템 장애로 결제 오류 급증",
                affected_categories=["주문/결제"],
                ratio_changes={
                    "배송": 0.15,
                    "반품/교환": 0.10,
                    "환불": 0.15,
                    "상품품질": 0.05,
                    "주문/결제": 0.50,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="택배사 파업",
                code="courier_strike",
                description="주요 택배사 파업으로 배송 중단/지연",
                affected_categories=["배송", "반품/교환"],
                ratio_changes={
                    "배송": 0.55,
                    "반품/교환": 0.20,
                    "환불": 0.10,
                    "상품품질": 0.05,
                    "주문/결제": 0.05,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="시스템 점검",
                code="system_maintenance",
                description="쇼핑몰 시스템 점검으로 일부 서비스 장애",
                affected_categories=["주문/결제"],
                ratio_changes={
                    "배송": 0.20,
                    "반품/교환": 0.10,
                    "환불": 0.10,
                    "상품품질": 0.05,
                    "주문/결제": 0.50,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="대규모 할인행사 후",
                code="post_sale_event",
                description="블랙프라이데이/11절 등 대규모 할인 후 반품/환불 급증",
                affected_categories=["반품/교환", "환불"],
                ratio_changes={
                    "배송": 0.20,
                    "반품/교환": 0.40,
                    "환불": 0.25,
                    "상품품질": 0.05,
                    "주문/결제": 0.05,
                    "기타": 0.05,
                }
            ),
        ]
    
    def get_customer_types(self) -> List[CustomerTypeInfo]:
        return [
            CustomerTypeInfo(
                name="일반",
                code="normal",
                ratio=0.80,
                characteristics="정상적인 말투 사용 (존댓말 위주), 합리적인 요청, 상담사 안내에 협조적"
            ),
            CustomerTypeInfo(
                name="VIP",
                code="vip",
                ratio=0.08,
                characteristics="정중하지만 기대치가 높음, 상담사가 'VIP 고객님'이라고 호칭, 빠른 처리와 특별 대우 기대"
            ),
            CustomerTypeInfo(
                name="진상",
                code="difficult",
                ratio=0.12,
                characteristics="처음부터 화가 나 있거나 불만족 상태, 반말이나 거친 표현 사용 가능, 과도한 보상 요구"
            ),
        ]
    
    def get_product_samples(self) -> List[str]:
        return [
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
            "애플 맥북 프로 14",
            "소니 WH-1000XM5 헤드폰",
            "보스 사운드바 700",
            "캐논 EOS R6 Mark II",
            "오뚜기 진라면 멀티팩",
            "비비고 왕교자 1kg",
            "스타벅스 원두 1kg",
            "설화수 자음생 세럼",
            "SK-II 피테라 에센스",
            "맥 립스틱 러시안레드",
            "레고 스타워즈 세트",
            "플레이스테이션5 디스크 에디션",
        ]


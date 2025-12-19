# [advice from AI] 공공기관 도메인 설정
"""
공공기관 콜센터 도메인 - 민원, 증명서, 복지, 세금 등
"""
from typing import List
from src.domains.base import (
    BaseDomain, DomainRegistry, CategoryInfo, 
    SpecialIssueInfo, CustomerTypeInfo
)


@DomainRegistry.register
class PublicServiceDomain(BaseDomain):
    """공공기관 도메인"""
    
    @property
    def domain_id(self) -> str:
        return "public"
    
    @property
    def domain_name(self) -> str:
        return "공공기관"
    
    @property
    def company_name(self) -> str:
        return "시민행복콜센터"
    
    @property
    def greeting_template(self) -> str:
        return "안녕하세요, {company_name}입니다. {agent_name} 상담사입니다. 무엇을 도와드릴까요?"
    
    def get_categories(self) -> List[CategoryInfo]:
        return [
            CategoryInfo(
                name="민원접수",
                sub_categories=["민원신청", "민원조회", "민원이의", "진정/고발"],
                scenarios=[
                    "민원 접수하려고 하는데요",
                    "접수한 민원 처리 현황이 궁금해요",
                    "민원 처리 결과에 이의 있습니다",
                    "불법 주정차 신고하려고요",
                    "소음 민원 넣고 싶어요",
                ],
                ratio=0.25
            ),
            CategoryInfo(
                name="증명서발급",
                sub_categories=["주민등록", "가족관계", "인감증명", "납세증명", "기타증명"],
                scenarios=[
                    "주민등록등본 발급받으려고요",
                    "가족관계증명서 필요해요",
                    "인감증명서 발급해주세요",
                    "납세증명서 발급 받으려면요",
                    "온라인으로 발급 가능한가요?",
                ],
                ratio=0.20
            ),
            CategoryInfo(
                name="복지안내",
                sub_categories=["기초생활", "아동복지", "노인복지", "장애인복지", "긴급복지"],
                scenarios=[
                    "기초생활수급자 신청하려고요",
                    "아동수당 신청 방법 알려주세요",
                    "노인일자리 신청하고 싶어요",
                    "장애인 등록 절차가 어떻게 되나요?",
                    "긴급복지 지원 받을 수 있나요?",
                ],
                ratio=0.20
            ),
            CategoryInfo(
                name="세금문의",
                sub_categories=["지방세", "국세", "세금납부", "환급문의"],
                scenarios=[
                    "재산세 얼마나 나올까요?",
                    "자동차세 언제 내나요?",
                    "세금 납부 방법 알려주세요",
                    "환급금 조회하려고요",
                    "납부 기한 연장 가능한가요?",
                ],
                ratio=0.15
            ),
            CategoryInfo(
                name="시설예약",
                sub_categories=["체육시설", "문화시설", "교육시설", "공원/캠핑장"],
                scenarios=[
                    "수영장 예약하려고요",
                    "도서관 좌석 예약 어떻게 해요?",
                    "문화센터 강좌 신청하려고요",
                    "캠핑장 예약 가능한가요?",
                    "예약 취소하고 싶어요",
                ],
                ratio=0.10
            ),
            CategoryInfo(
                name="기타",
                sub_categories=["교통정보", "환경문의", "일반안내", "불편신고"],
                scenarios=[
                    "버스 노선 문의드려요",
                    "재활용 분리수거 방법 알려주세요",
                    "관할 주민센터가 어디예요?",
                    "담당 부서 연락처 알려주세요",
                ],
                ratio=0.10
            ),
        ]
    
    def get_special_issues(self) -> List[SpecialIssueInfo]:
        return [
            SpecialIssueInfo(
                name="연말정산 시즌",
                code="tax_season",
                description="연말정산 시기로 세금 관련 문의 급증",
                affected_categories=["세금문의", "증명서발급"],
                ratio_changes={
                    "민원접수": 0.10,
                    "증명서발급": 0.30,
                    "복지안내": 0.10,
                    "세금문의": 0.40,
                    "시설예약": 0.05,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="선거 기간",
                code="election_period",
                description="선거 관련 문의 및 투표 안내 급증",
                affected_categories=["기타", "민원접수"],
                ratio_changes={
                    "민원접수": 0.20,
                    "증명서발급": 0.15,
                    "복지안내": 0.10,
                    "세금문의": 0.05,
                    "시설예약": 0.10,
                    "기타": 0.40,
                }
            ),
            SpecialIssueInfo(
                name="재난상황",
                code="disaster",
                description="자연재해/재난으로 긴급 지원 문의 급증",
                affected_categories=["복지안내", "민원접수"],
                ratio_changes={
                    "민원접수": 0.30,
                    "증명서발급": 0.05,
                    "복지안내": 0.45,
                    "세금문의": 0.05,
                    "시설예약": 0.05,
                    "기타": 0.10,
                }
            ),
            SpecialIssueInfo(
                name="시스템 점검",
                code="system_maintenance",
                description="정부24 등 시스템 점검으로 민원 처리 지연",
                affected_categories=["증명서발급", "민원접수"],
                ratio_changes={
                    "민원접수": 0.35,
                    "증명서발급": 0.35,
                    "복지안내": 0.10,
                    "세금문의": 0.10,
                    "시설예약": 0.05,
                    "기타": 0.05,
                }
            ),
        ]
    
    def get_customer_types(self) -> List[CustomerTypeInfo]:
        return [
            CustomerTypeInfo(
                name="일반",
                code="normal",
                ratio=0.70,
                characteristics="일반 시민, 정상적인 문의"
            ),
            CustomerTypeInfo(
                name="진상",
                code="difficult",
                ratio=0.10,
                characteristics="행정 불만, 과도한 요구, 감정적 항의"
            ),
            CustomerTypeInfo(
                name="고령",
                code="elderly",
                ratio=0.15,
                characteristics="디지털 소외, 상세 설명 필요, 천천히 안내"
            ),
            CustomerTypeInfo(
                name="긴급",
                code="urgent",
                ratio=0.05,
                characteristics="긴급한 상황, 빠른 처리 요청, 다급한 말투"
            ),
        ]
    
    def get_product_samples(self) -> List[str]:
        return [
            "주민등록등본",
            "주민등록초본",
            "가족관계증명서",
            "기본증명서",
            "인감증명서",
            "납세증명서",
            "건축물대장",
            "토지이용계획확인서",
            "기초생활수급",
            "긴급복지지원",
            "아동수당",
            "노령연금",
            "장애인연금",
            "재산세",
            "자동차세",
            "지방소득세",
            "수영장 이용권",
            "도서관 대출카드",
            "문화센터 수강권",
        ]


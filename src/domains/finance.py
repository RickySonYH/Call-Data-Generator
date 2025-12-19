# [advice from AI] 금융권 도메인 설정
"""
금융권 콜센터 도메인 - 계좌, 카드, 대출, 이체 등
"""
from typing import List
from src.domains.base import (
    BaseDomain, DomainRegistry, CategoryInfo, 
    SpecialIssueInfo, CustomerTypeInfo
)


@DomainRegistry.register
class FinanceDomain(BaseDomain):
    """금융권 도메인"""
    
    @property
    def domain_id(self) -> str:
        return "finance"
    
    @property
    def domain_name(self) -> str:
        return "금융"
    
    @property
    def company_name(self) -> str:
        return "스마트뱅크"
    
    @property
    def greeting_template(self) -> str:
        return "안녕하세요, {company_name} 고객센터 {agent_name}입니다. 본인 확인 후 상담 도와드리겠습니다."
    
    def get_categories(self) -> List[CategoryInfo]:
        return [
            CategoryInfo(
                name="계좌관리",
                sub_categories=["잔액조회", "거래내역", "계좌개설", "계좌해지", "비밀번호변경"],
                scenarios=[
                    "잔액이 맞지 않는 것 같아요",
                    "거래내역 확인하고 싶습니다",
                    "새 계좌를 개설하고 싶어요",
                    "사용하지 않는 계좌 해지하려고요",
                    "비밀번호를 변경하고 싶습니다",
                    "통장 재발급 받고 싶어요",
                ],
                ratio=0.25
            ),
            CategoryInfo(
                name="카드",
                sub_categories=["카드신청", "한도조회", "한도변경", "카드분실", "결제내역"],
                scenarios=[
                    "신용카드 신청하고 싶습니다",
                    "카드 한도가 얼마인지 궁금해요",
                    "한도를 올리고 싶습니다",
                    "카드를 분실했어요",
                    "이번 달 결제 금액이 이상해요",
                    "해외 결제가 안 됩니다",
                ],
                ratio=0.25
            ),
            CategoryInfo(
                name="대출",
                sub_categories=["대출신청", "금리조회", "상환문의", "대출연장", "중도상환"],
                scenarios=[
                    "대출 가능 금액이 궁금합니다",
                    "현재 대출 금리가 어떻게 되나요",
                    "이번 달 상환 금액 확인하려고요",
                    "대출 만기 연장하고 싶습니다",
                    "중도상환 수수료가 있나요",
                ],
                ratio=0.20
            ),
            CategoryInfo(
                name="이체/송금",
                sub_categories=["이체한도", "이체오류", "자동이체", "해외송금"],
                scenarios=[
                    "이체가 안 됩니다",
                    "이체 한도를 늘리고 싶어요",
                    "자동이체 등록하려고요",
                    "해외로 송금하고 싶습니다",
                    "이체한 돈이 안 들어갔대요",
                ],
                ratio=0.15
            ),
            CategoryInfo(
                name="분실/사고",
                sub_categories=["카드분실", "통장분실", "보이스피싱", "명의도용"],
                scenarios=[
                    "카드를 잃어버렸어요, 정지해주세요",
                    "통장을 분실했습니다",
                    "보이스피싱 당한 것 같아요",
                    "모르는 계좌에서 출금됐어요",
                ],
                ratio=0.10
            ),
            CategoryInfo(
                name="기타",
                sub_categories=["인터넷뱅킹", "모바일뱅킹", "OTP", "공인인증서"],
                scenarios=[
                    "인터넷뱅킹 가입하려고요",
                    "앱이 안 열려요",
                    "OTP 등록하고 싶습니다",
                    "공인인증서 재발급 받으려고요",
                ],
                ratio=0.05
            ),
        ]
    
    def get_special_issues(self) -> List[SpecialIssueInfo]:
        return [
            SpecialIssueInfo(
                name="전산 장애",
                code="system_failure",
                description="은행 전산 시스템 장애로 거래 불가",
                affected_categories=["이체/송금", "계좌관리"],
                ratio_changes={
                    "계좌관리": 0.30,
                    "카드": 0.10,
                    "대출": 0.05,
                    "이체/송금": 0.45,
                    "분실/사고": 0.05,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="금리 인상 발표",
                code="rate_increase",
                description="기준금리 인상으로 대출 금리 문의 급증",
                affected_categories=["대출"],
                ratio_changes={
                    "계좌관리": 0.15,
                    "카드": 0.15,
                    "대출": 0.50,
                    "이체/송금": 0.10,
                    "분실/사고": 0.05,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="대규모 보이스피싱",
                code="phishing_attack",
                description="보이스피싱 피해 급증으로 신고 문의 증가",
                affected_categories=["분실/사고"],
                ratio_changes={
                    "계좌관리": 0.15,
                    "카드": 0.10,
                    "대출": 0.10,
                    "이체/송금": 0.15,
                    "분실/사고": 0.45,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="앱 장애",
                code="app_failure",
                description="모바일뱅킹 앱 오류로 접속 불가",
                affected_categories=["기타"],
                ratio_changes={
                    "계좌관리": 0.20,
                    "카드": 0.15,
                    "대출": 0.10,
                    "이체/송금": 0.20,
                    "분실/사고": 0.05,
                    "기타": 0.30,
                }
            ),
        ]
    
    def get_customer_types(self) -> List[CustomerTypeInfo]:
        return [
            CustomerTypeInfo(
                name="일반",
                code="normal",
                ratio=0.75,
                characteristics="정상적인 말투, 본인 확인에 협조적"
            ),
            CustomerTypeInfo(
                name="VIP",
                code="vip",
                ratio=0.10,
                characteristics="프라이빗뱅킹 고객, 전담 상담 기대, 'VIP 고객님' 호칭"
            ),
            CustomerTypeInfo(
                name="진상",
                code="difficult",
                ratio=0.10,
                characteristics="금융 피해로 화가 난 상태, 즉각적인 해결 요구, 감정적"
            ),
            CustomerTypeInfo(
                name="고령",
                code="elderly",
                ratio=0.05,
                characteristics="디지털 기기 사용 어려움, 천천히 설명 필요, 정중하고 친절하게"
            ),
        ]
    
    def get_product_samples(self) -> List[str]:
        return [
            "자유입출금 통장",
            "정기예금 1년",
            "적금 자유적립식",
            "신용카드 플래티넘",
            "체크카드 캐시백",
            "주택담보대출",
            "신용대출",
            "전세자금대출",
            "자동차할부",
            "마이너스통장",
            "외화예금 달러",
            "펀드 투자계좌",
            "ISA 계좌",
            "연금저축",
            "보험 연계 상품",
        ]


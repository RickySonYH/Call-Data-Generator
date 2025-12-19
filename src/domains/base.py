# [advice from AI] 기본 도메인 클래스
"""
모든 도메인의 기본이 되는 추상 클래스 및 레지스트리
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Type
from enum import Enum


@dataclass
class CategoryInfo:
    """카테고리 정보"""
    name: str
    sub_categories: List[str]
    scenarios: List[str]
    ratio: float = 0.0  # 기본 비율


@dataclass
class SpecialIssueInfo:
    """특별 이슈 정보"""
    name: str
    code: str
    description: str
    affected_categories: List[str]  # 영향 받는 카테고리
    ratio_changes: Dict[str, float]  # 카테고리별 비율 변경


@dataclass
class CustomerTypeInfo:
    """고객 유형 정보"""
    name: str
    code: str
    ratio: float
    characteristics: str  # 특성 설명


class BaseDomain(ABC):
    """도메인 기본 클래스"""
    
    @property
    @abstractmethod
    def domain_id(self) -> str:
        """도메인 고유 ID"""
        pass
    
    @property
    @abstractmethod
    def domain_name(self) -> str:
        """도메인 이름 (한글)"""
        pass
    
    @property
    @abstractmethod
    def company_name(self) -> str:
        """기본 회사명"""
        pass
    
    @property
    @abstractmethod
    def greeting_template(self) -> str:
        """상담사 인사말 템플릿"""
        pass
    
    @abstractmethod
    def get_categories(self) -> List[CategoryInfo]:
        """카테고리 목록 반환"""
        pass
    
    @abstractmethod
    def get_special_issues(self) -> List[SpecialIssueInfo]:
        """특별 이슈 목록 반환"""
        pass
    
    @abstractmethod
    def get_customer_types(self) -> List[CustomerTypeInfo]:
        """고객 유형 목록 반환"""
        pass
    
    @abstractmethod
    def get_product_samples(self) -> List[str]:
        """상품/서비스 샘플 목록 반환"""
        pass
    
    def get_category_ratios(self, special_issue: Optional[str] = None) -> Dict[str, float]:
        """카테고리별 비율 반환 (특별 이슈 적용)"""
        categories = self.get_categories()
        ratios = {cat.name: cat.ratio for cat in categories}
        
        if special_issue:
            for issue in self.get_special_issues():
                if issue.code == special_issue:
                    for cat_name, new_ratio in issue.ratio_changes.items():
                        if cat_name in ratios:
                            ratios[cat_name] = new_ratio
                    break
        
        # 비율 정규화
        total = sum(ratios.values())
        if total > 0:
            ratios = {k: v/total for k, v in ratios.items()}
        
        return ratios
    
    def get_system_prompt(self) -> str:
        """도메인별 시스템 프롬프트"""
        return f"""당신은 {self.domain_name} 콜센터 상담 대화록을 생성하는 AI입니다.
실제 한국 {self.domain_name} 분야의 상담 대화처럼 자연스럽고 현실적인 대화를 생성해야 합니다.

규칙:
1. 상담사는 항상 존댓말과 정중한 어조를 사용합니다.
2. 고객은 다양한 말투를 사용할 수 있습니다 (존댓말, 반말, 불만 표현 등).
3. 실제 상담처럼 인사, 본론, 마무리 구조를 갖춥니다.
4. 구체적인 정보를 포함합니다 (번호, 날짜, 금액 등).
5. 대화는 15~30턴 정도로 구성합니다.
6. 각 발화는 1~3문장 정도입니다.
7. 반복되는 표현이나 뻔한 대화를 피하고 다양하게 작성합니다."""


class DomainRegistry:
    """도메인 레지스트리"""
    
    _domains: Dict[str, Type[BaseDomain]] = {}
    
    @classmethod
    def register(cls, domain_class: Type[BaseDomain]) -> Type[BaseDomain]:
        """도메인 등록 데코레이터"""
        instance = domain_class()
        cls._domains[instance.domain_id] = domain_class
        return domain_class
    
    @classmethod
    def get(cls, domain_id: str) -> Optional[BaseDomain]:
        """도메인 인스턴스 반환"""
        domain_class = cls._domains.get(domain_id)
        if domain_class:
            return domain_class()
        return None
    
    @classmethod
    def get_all(cls) -> Dict[str, BaseDomain]:
        """모든 도메인 인스턴스 반환"""
        return {k: v() for k, v in cls._domains.items()}
    
    @classmethod
    def list_domains(cls) -> List[Dict[str, str]]:
        """도메인 목록 반환"""
        result = []
        for domain_id, domain_class in cls._domains.items():
            instance = domain_class()
            result.append({
                "id": domain_id,
                "name": instance.domain_name,
                "company": instance.company_name,
            })
        return result


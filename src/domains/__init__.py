# [advice from AI] 도메인 패키지
"""
콜센터 도메인별 설정 모듈
- 이커머스, 금융권, 통신사, 공공기관 등
"""
from src.domains.base import BaseDomain, DomainRegistry
from src.domains.ecommerce import EcommerceDomain
from src.domains.finance import FinanceDomain
from src.domains.telecom import TelecomDomain
from src.domains.public_service import PublicServiceDomain

__all__ = [
    "BaseDomain",
    "DomainRegistry",
    "EcommerceDomain",
    "FinanceDomain",
    "TelecomDomain",
    "PublicServiceDomain",
]


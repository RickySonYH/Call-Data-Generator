# [advice from AI] Ollama API 클라이언트
"""
Ollama LLM API와 통신하는 클라이언트
"""
import os
import httpx
import json
from typing import Optional, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OllamaClient:
    """Ollama API 클라이언트"""
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        model: str = "qwen2.5:14b",
        timeout: float = 120.0
    ):
        # [advice from AI] 환경 변수 또는 기본값 사용
        self.host = host or os.getenv("OLLAMA_HOST", "localhost")
        self.port = port or int(os.getenv("OLLAMA_PORT", "11434"))
        self.model = model
        self.timeout = timeout
        self.base_url = f"http://{self.host}:{self.port}"
        
    async def health_check(self) -> bool:
        """서버 상태 확인"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama 서버 연결 실패: {e}")
            return False
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.8,
        max_tokens: int = 4096,
    ) -> str:
        """
        텍스트 생성
        
        Args:
            prompt: 사용자 프롬프트
            system_prompt: 시스템 프롬프트
            temperature: 생성 온도 (창의성)
            max_tokens: 최대 토큰 수
            
        Returns:
            생성된 텍스트
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "")
                
        except httpx.TimeoutException:
            logger.error("Ollama API 타임아웃")
            raise
        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama API 오류: {e.response.status_code}")
            raise
        except Exception as e:
            logger.error(f"Ollama API 예외: {e}")
            raise
    
    async def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
    ) -> Dict[str, Any]:
        """
        JSON 형식으로 생성
        
        Returns:
            파싱된 JSON 딕셔너리
        """
        # [advice from AI] JSON 출력을 강제하는 프롬프트 추가
        json_prompt = f"""{prompt}

반드시 유효한 JSON 형식으로만 응답하세요. 다른 텍스트는 포함하지 마세요."""
        
        result = await self.generate(
            prompt=json_prompt,
            system_prompt=system_prompt,
            temperature=temperature
        )
        
        # JSON 파싱 시도
        try:
            # JSON 블록 추출 시도
            if "```json" in result:
                start = result.find("```json") + 7
                end = result.find("```", start)
                result = result[start:end].strip()
            elif "```" in result:
                start = result.find("```") + 3
                end = result.find("```", start)
                result = result[start:end].strip()
            
            return json.loads(result)
        except json.JSONDecodeError as e:
            logger.warning(f"JSON 파싱 실패, 재시도: {e}")
            # 간단한 정리 후 재시도
            cleaned = result.strip()
            if cleaned.startswith("{") or cleaned.startswith("["):
                # 마지막 유효한 괄호까지 찾기
                try:
                    return json.loads(cleaned)
                except:
                    pass
            raise ValueError(f"JSON 파싱 실패: {result[:200]}")


# [advice from AI] 싱글톤 인스턴스
_client: Optional[OllamaClient] = None


def get_ollama_client() -> OllamaClient:
    """Ollama 클라이언트 싱글톤 반환"""
    global _client
    if _client is None:
        _client = OllamaClient()
    return _client


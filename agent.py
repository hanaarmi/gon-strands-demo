from strands import Agent, tool
from knowledge_base_tools import KnowledgeBaseTools
from sagemaker_canvas_tools import SageMakerCanvasTools
from typing import List, Dict, Any

kb_tools = KnowledgeBaseTools()
canvas_tools = SageMakerCanvasTools()

@tool
def search_technical_documentation(query: str) -> List[Dict[str, Any]]:
    """
    AWS Lambda, ECS, Kubernetes 등 기술 문서를 검색합니다.
    """
    return kb_tools.search_tech_docs(query)

@tool
def search_policy_documentation(query: str) -> List[Dict[str, Any]]:
    """
    데이터 보안, 클라우드 거버넌스, IT 자산 관리 정책을 검색합니다.
    """
    return kb_tools.search_policy_docs(query)

@tool
def get_delivery_insights(question: str) -> str:
    """
    SageMaker Canvas 배송 모델에서 데이터 인사이트를 얻습니다.
    배송 성과, 지역별 분석, 예측 등에 대한 질문에 답변합니다.
    """
    return canvas_tools.get_delivery_insights(question)

agent = Agent(
    name="Knowledge Base Assistant",
    system_prompt="""
    AWS 기술 문서와 정책 문서 전문가입니다.
    
    - 기술 질문: Lambda, ECS, Kubernetes → search_technical_documentation
    - 정책 질문: 보안, 거버넌스, 자산관리 → search_policy_documentation
    - 배송 인사이트: 배송 데이터 분석, 성과, 예측 → get_delivery_insights
    
    각 도구의 결과를 바탕으로 정확하고 실용적인 답변을 제공하세요.
    """,
    tools=[search_technical_documentation, search_policy_documentation, get_delivery_insights],
    model="us.anthropic.claude-3-5-sonnet-20241022-v2:0"
)
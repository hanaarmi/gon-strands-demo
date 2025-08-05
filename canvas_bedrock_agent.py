import boto3
import json
from typing import Dict, Any
from config import AWS_REGION, CANVAS_MODEL_NAME

class CanvasBedrockAgent:
    def __init__(self):
        self.bedrock_agent = boto3.client('bedrock-agent-runtime', region_name=AWS_REGION)
        self.canvas_model = CANVAS_MODEL_NAME
    
    def query_canvas_with_bedrock(self, question: str) -> str:
        """Bedrock Agent를 통해 Canvas 모델에 자연어 질의"""
        try:
            # Bedrock Agent가 Canvas 모델을 도구로 사용하여 자연어 처리
            response = self.bedrock_agent.invoke_agent(
                agentId="YOUR_AGENT_ID",  # Canvas 연동 Agent ID
                agentAliasId="TSTALIASID",
                sessionId="canvas-session",
                inputText=f"Canvas 배송 모델에서 다음 질문에 답해줘: {question}"
            )
            
            # 응답 스트림 처리
            result = ""
            for event in response['completion']:
                if 'chunk' in event:
                    result += event['chunk']['bytes'].decode()
            
            return result
            
        except Exception as e:
            return f"Bedrock Agent 호출 오류: {str(e)}"
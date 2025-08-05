import boto3
from typing import List, Dict, Any
from config import TECH_KB_ID, POLICY_KB_ID, AWS_REGION

class KnowledgeBaseTools:
    def __init__(self):
        self.bedrock_client = boto3.client('bedrock-agent-runtime', region_name=AWS_REGION)
    
    def search_tech_docs(self, query: str) -> List[Dict[str, Any]]:
        """기술 문서 Knowledge Base에서 검색"""
        response = self.bedrock_client.retrieve(
            knowledgeBaseId=TECH_KB_ID,
            retrievalQuery={'text': query},
            retrievalConfiguration={'vectorSearchConfiguration': {'numberOfResults': 5}}
        )
        return [{
            'content': item['content']['text'],
            'score': item['score']
        } for item in response.get('retrievalResults', [])]
    
    def search_policy_docs(self, query: str) -> List[Dict[str, Any]]:
        """정책 문서 Knowledge Base에서 검색"""
        response = self.bedrock_client.retrieve(
            knowledgeBaseId=POLICY_KB_ID,
            retrievalQuery={'text': query},
            retrievalConfiguration={'vectorSearchConfiguration': {'numberOfResults': 5}}
        )
        return [{
            'content': item['content']['text'],
            'score': item['score']
        } for item in response.get('retrievalResults', [])]
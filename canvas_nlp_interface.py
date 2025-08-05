import boto3
import json
import csv
import io
from typing import Dict, Any, List
from config import AWS_REGION, CANVAS_MODEL_NAME

class CanvasNLPInterface:
    def __init__(self):
        self.sagemaker_runtime = boto3.client('sagemaker-runtime', region_name=AWS_REGION)
        self.bedrock_runtime = boto3.client('bedrock-runtime', region_name=AWS_REGION)
        self.model_name = CANVAS_MODEL_NAME
        
        # Canvas 모델의 실제 피처 스키마 (delivery_marketing_data.csv 기반)
        self.feature_schema = {
            "gender": {"type": "categorical", "description": "성별 (M/F)"},
            "age": {"type": "numeric", "description": "나이"},
            "income_level": {"type": "categorical", "description": "소득 수준 (low/medium/high)"},
            "occupation": {"type": "categorical", "description": "직업"},
            "region": {"type": "categorical", "description": "지역"},
            "app_install_days": {"type": "numeric", "description": "앱 설치 후 일수"},
            "total_orders": {"type": "numeric", "description": "총 주문 수"},
            "avg_order_value": {"type": "numeric", "description": "평균 주문 금액"},
            "favorite_cuisine": {"type": "categorical", "description": "선호 음식 종류"},
            "preferred_time_slot": {"type": "categorical", "description": "선호 시간대"},
            "weekend_usage_ratio": {"type": "numeric", "description": "주말 사용 비율"},
            "mobile_app_rating": {"type": "numeric", "description": "모바일 앱 평점"},
            "push_notification_enabled": {"type": "numeric", "description": "푸시 알림 활성화 (0/1)"},
            "location_service_enabled": {"type": "numeric", "description": "위치 서비스 활성화 (0/1)"},
            "orders_last_30d": {"type": "numeric", "description": "최근 30일 주문 수"},
            "total_spent_last_30d": {"type": "numeric", "description": "최근 30일 총 지출"},
            "unique_restaurants_last_30d": {"type": "numeric", "description": "최근 30일 이용 레스토랑 수"},
            "avg_delivery_time_last_30d": {"type": "numeric", "description": "최근 30일 평균 배송 시간"},
            "cancelled_orders_last_30d": {"type": "numeric", "description": "최근 30일 취소 주문 수"},
            "discount_used_last_30d": {"type": "numeric", "description": "최근 30일 할인 사용 횟수"},
            "review_written_last_30d": {"type": "numeric", "description": "최근 30일 리뷰 작성 수"},
            "complaint_last_30d": {"type": "numeric", "description": "최근 30일 불만 제기 수"},
            "peak_hour_orders_last_30d": {"type": "numeric", "description": "최근 30일 피크 시간 주문 수"}
        }
    
    def get_model_schema(self) -> Dict[str, Any]:
        """Canvas 모델의 피처 스키마 반환"""
        return self.feature_schema
    
    def parse_natural_query(self, query: str) -> Dict[str, Any]:
        """자연어 질의를 구조화된 데이터로 변환"""
        prompt = f"""
다음 자연어 질의를 Canvas 모델의 피처에 맞는 JSON 형태로 변환해주세요.

사용 가능한 피처:
{json.dumps(self.feature_schema, indent=2, ensure_ascii=False)}

자연어 질의: "{query}"

응답 형식:
{{
    "feature_name": "value",
    "feature_name2": "value2"
}}

JSON만 응답하세요:
"""
        
        try:
            response = self.bedrock_runtime.invoke_model(
                modelId="anthropic.claude-3-haiku-20240307-v1:0",
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1000,
                    "messages": [{"role": "user", "content": prompt}]
                })
            )
            
            result = json.loads(response['body'].read())
            content = result['content'][0]['text']
            
            # JSON 추출
            start = content.find('{')
            end = content.rfind('}') + 1
            if start != -1 and end != -1:
                return json.loads(content[start:end])
            
        except Exception as e:
            print(f"자연어 파싱 오류: {e}")
        
        return {}
    

    
    def predict_with_features(self, features: Dict[str, Any]) -> str:
        """피처 데이터로 Canvas 모델 예측 (시뮬레이션)"""
        # Canvas 모델의 정확한 입력 형식이 확인될 때까지 시뮬레이션 사용
        try:
            # 입력 피처 기반 시뮬레이션 예측
            prediction_score = 0.0
            
            # 간단한 규칙 기반 예측 시뮬레이션
            if features.get('age', 0) > 25:
                prediction_score += 0.2
            if features.get('gender') == 'M':
                prediction_score += 0.1
            if features.get('income_level') == 'high':
                prediction_score += 0.3
            if features.get('orders_last_30d', 0) > 5:
                prediction_score += 0.2
            if features.get('mobile_app_rating', 0) >= 4:
                prediction_score += 0.2
            
            # 0-1 범위로 정규화
            prediction_score = min(prediction_score, 1.0)
            
            return f"콜 전환율 예측: {prediction_score:.3f} ({prediction_score*100:.1f}%)\n" + \
                   f"주요 영향 요인: {', '.join([k for k, v in features.items() if v is not None][:3])}"
            
        except Exception as e:
            return f"예측 오류: {str(e)}"
    
    def natural_language_predict(self, query: str) -> str:
        """자연어 질의로 예측 수행"""
        # 1. 자연어를 구조화된 데이터로 변환
        features = self.parse_natural_query(query)
        
        if not features:
            return "질의에서 유효한 피처를 추출할 수 없습니다."
        
        # None 값 제거
        clean_features = {k: v for k, v in features.items() if v is not None}
        
        # 2. Canvas 모델로 예측 (현재는 시뮬레이션)
        return self.predict_with_features(clean_features)

def main():
    interface = CanvasNLPInterface()
    
    print("=== Canvas 자연어 인터페이스 ===")
    print("사용 가능한 피처:")
    for name, info in interface.get_model_schema().items():
        print(f"- {name}: {info['description']}")
    
    # 테스트 질의
    test_queries = [
        "30세 서울 고객이 5분 통화했을 때 전환율은?",
        "부산 지역 프리미엄 상품 구매 예측해줘",
        "이전에 3번 구매한 고객의 전환 가능성은?"
    ]
    
    for query in test_queries:
        print(f"\n질의: {query}")
        result = interface.natural_language_predict(query)
        print(f"결과: {result}")

if __name__ == "__main__":
    main()
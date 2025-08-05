import boto3
import json
import csv
from typing import Dict, Any, List
from config import AWS_REGION, CANVAS_MODEL_NAME

class SageMakerCanvasTools:
    def __init__(self):
        self.sagemaker_runtime = boto3.client('sagemaker-runtime', region_name=AWS_REGION)
        self.model_name = CANVAS_MODEL_NAME
        self._feature_headers = None
        self._load_feature_headers()
    
    def _load_feature_headers(self):
        """CSV에서 피처 헤더 로드"""
        try:
            with open('delivery_marketing_data.csv', 'r') as f:
                reader = csv.reader(f)
                headers = next(reader)[:-1]  # call_conversion 제외
                self._feature_headers = headers
        except Exception as e:
            print(f"⚠️ CSV 헤더 로드 실패: {e}")
            self._feature_headers = []
    
    def invoke_endpoint(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """실제 SageMaker 엔드포인트 호출"""
        try:
            # 47개 피처가 필요하므로 실제 CSV 데이터 사용
            with open('delivery_marketing_data.csv', 'r') as f:
                reader = csv.reader(f)
                next(reader)  # 헤더 스킵
                first_row = next(reader)[:-1]  # call_conversion 제외
            
            print(f"🔍 Canvas 엔드포인트 호출 상세 로그:")
            print(f"  📥 입력 데이터: {data}")
            
            # 입력 데이터로 일부 값 업데이트
            updated_fields = []
            for i, header in enumerate(self._feature_headers):
                if header in data:
                    old_value = first_row[i]
                    first_row[i] = str(data[header])
                    updated_fields.append(f"{header}: {old_value} → {data[header]}")
            
            if updated_fields:
                print(f"  🔄 업데이트된 필드: {updated_fields}")
            else:
                print(f"  ℹ️  기본 샘플 데이터 사용")
            
            print(f"  📊 전송 데이터 (처음 10개): {first_row[:10]}")
            print(f"  🎯 엔드포인트: {self.model_name}")
            
            response = self.sagemaker_runtime.invoke_endpoint(
                EndpointName=self.model_name,
                ContentType='text/csv',
                Body=','.join(first_row)
            )
            
            # CSV 응답 파싱
            raw_response = response['Body'].read().decode().strip()
            print(f"  📤 원시 응답: {raw_response}")
            
            parts = raw_response.split(',')
            predicted_label = int(parts[0])
            probability = float(parts[1])
            
            print(f"  📈 예측 결과: 라벨={predicted_label}, 확률={probability:.3f}")
            
            return {
                'prediction': {
                    'predicted_label': predicted_label,
                    'probability': probability,
                    'confidence': 'high' if abs(probability - 0.5) > 0.3 else 'medium'
                },
                'model': self.model_name,
                'status': 'success'
            }
            
        except Exception as e:
            print(f"  ❌ 엔드포인트 호출 실패: {e}")
            return {
                'error': str(e),
                'model': self.model_name,
                'status': 'error'
            }
    
    def _parse_natural_language(self, question: str) -> Dict[str, Any]:
        """자연어를 CSV 데이터로 변환"""
        data = {}
        
        # 나이 추출
        if '20대' in question:
            data['age'] = '25'
        elif '30대' in question:
            data['age'] = '35'
        elif '40대' in question:
            data['age'] = '45'
        elif '50대' in question:
            data['age'] = '55'
        
        # 성별 추출
        if '남자' in question or '남성' in question:
            data['gender'] = 'M'
        elif '여자' in question or '여성' in question:
            data['gender'] = 'F'
        
        # 소득 수준
        if '고소득' in question or '부자' in question:
            data['income_level'] = 'high'
        elif '저소득' in question:
            data['income_level'] = 'low'
        elif '중소득' in question:
            data['income_level'] = 'medium'
        
        # 직업
        if '사무직' in question or '회사원' in question:
            data['occupation'] = 'office_worker'
        elif '전문직' in question:
            data['occupation'] = 'professional'
        elif '학생' in question:
            data['occupation'] = 'student'
        
        # 지역
        if '서울' in question:
            data['region'] = 'seoul'
        elif '부산' in question:
            data['region'] = 'busan'
        elif '대구' in question:
            data['region'] = 'daegu'
        elif '인천' in question:
            data['region'] = 'incheon'
        
        return data
    
    def _predict_multiple_samples(self, parsed_data: Dict[str, Any], num_samples: int = 10) -> List[Dict[str, Any]]:
        """여러 샘플 데이터로 예측 수행"""
        predictions = []
        
        try:
            with open('delivery_marketing_data.csv', 'r') as f:
                reader = csv.reader(f)
                next(reader)  # 헤더 스킵
                
                # 처음 10개 데이터 사용
                for i, row in enumerate(reader):
                    if i >= num_samples:
                        break
                    
                    sample_data = row[:-1]  # call_conversion 제외
                    
                    # parsed_data로 일부 필드 업데이트
                    for j, header in enumerate(self._feature_headers):
                        if header in parsed_data:
                            sample_data[j] = str(parsed_data[header])
                    
                    # 예측 수행
                    response = self.sagemaker_runtime.invoke_endpoint(
                        EndpointName=self.model_name,
                        ContentType='text/csv',
                        Body=','.join(sample_data)
                    )
                    
                    raw_response = response['Body'].read().decode().strip()
                    parts = raw_response.split(',')
                    
                    predictions.append({
                        'predicted_label': int(parts[0]),
                        'probability': float(parts[1])
                    })
                    
        except Exception as e:
            print(f"⚠️ 여러 샘플 예측 실패: {e}")
            
        return predictions
    
    def get_delivery_insights(self, question: str) -> str:
        """배송 관련 인사이트 질의"""
        print(f"\n🤖 Canvas 인사이트 질의: '{question}'")
        
        # 자연어에서 데이터 추출
        parsed_data = self._parse_natural_language(question)
        print(f"🔍 자연어에서 추출된 데이터: {parsed_data}")
        
        # 여러 샘플로 예측 수행
        predictions = self._predict_multiple_samples(parsed_data, num_samples=10)
        
        if predictions:
            # 통계 계산
            conversion_rates = [p['predicted_label'] for p in predictions]
            # 전환 확률 = label이 1이면 probability, 0이면 1-probability
            conversion_probs = [p['probability'] if p['predicted_label'] == 1 else 1-p['probability'] for p in predictions]
            
            avg_conversion = sum(conversion_rates) / len(conversion_rates)
            avg_conversion_prob = sum(conversion_probs) / len(conversion_probs)
            
            return f"""Canvas 모델 분석 결과 (10개 샘플 기준):
📊 평균 전환율: {avg_conversion:.1%}
📈 평균 전환 확률: {avg_conversion_prob:.1%}
🎯 예측 분포: 전환 {sum(conversion_rates)}개, 비전환 {len(conversion_rates)-sum(conversion_rates)}개
💡 '{question}' 조건의 고객 그룹 분석 완료
📋 적용된 필터: {parsed_data}
🔍 개별 예측: {[(p['predicted_label'], f"{p['probability']:.3f}") for p in predictions]}"""
        else:
            return "Canvas 모델 호출 실패"
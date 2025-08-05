#!/usr/bin/env python3
import asyncio
import json
import boto3
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from config import AWS_REGION, CANVAS_MODEL_NAME

app = Server("canvas-delivery-server")

# Canvas 모델 클라이언트
sagemaker_runtime = boto3.client('sagemaker-runtime', region_name=AWS_REGION)

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="get_column_impact",
            description="Canvas 모델에서 각 컬럼이 예측에 미치는 영향도를 분석합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "feature_name": {
                        "type": "string",
                        "description": "분석할 피처/컬럼명"
                    }
                }
            }
        ),
        Tool(
            name="predict_call_conversion",
            description="주어진 데이터로 콜 전환율을 예측합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "data": {
                        "type": "object",
                        "description": "예측에 사용할 입력 데이터 (JSON 형태)"
                    }
                },
                "required": ["data"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "get_column_impact":
        feature_name = arguments.get("feature_name", "")
        
        # Canvas 모델의 피처 중요도 분석 (시뮬레이션)
        impact_data = {
            "region": "높음 (35%) - 지역별 배송 성과 차이가 큼",
            "delivery_time": "매우 높음 (45%) - 배송 시간이 전환율에 가장 큰 영향",
            "customer_type": "중간 (20%) - 고객 유형별 차이 존재",
            "call_duration": "높음 (30%) - 통화 시간과 전환율 상관관계",
            "previous_orders": "중간 (25%) - 이전 주문 이력 영향"
        }
        
        result = impact_data.get(feature_name, f"'{feature_name}' 피처의 영향도 데이터를 찾을 수 없습니다")
        
        return [TextContent(
            type="text",
            text=f"컬럼 '{feature_name}' 영향도 분석:\n{result}"
        )]
    
    elif name == "predict_call_conversion":
        input_data = arguments.get("data", {})
        
        try:
            # Canvas 모델 호출을 위한 데이터 형식 변환
            features = []
            for key, value in input_data.items():
                features.append(str(value))
            
            payload = {
                "data": {
                    "features": {
                        "values": [features]
                    }
                }
            }
            
            response = sagemaker_runtime.invoke_endpoint(
                EndpointName=CANVAS_MODEL_NAME,
                ContentType='application/json',
                Body=json.dumps(payload)
            )
            
            result = json.loads(response['Body'].read().decode())
            
            return [TextContent(
                type="text",
                text=f"콜 전환율 예측 결과:\n{json.dumps(result, indent=2, ensure_ascii=False)}"
            )]
            
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"예측 오류: {str(e)}\n\n입력 데이터 형식을 확인해주세요."
            )]

async def main():
    async with stdio_server() as streams:
        await app.run(streams[0], streams[1], {})

if __name__ == "__main__":
    asyncio.run(main())
# WBK Strands Demo

AWS Bedrock을 사용한 Knowledge Base Assistant입니다. 기술 문서와 정책 문서를 검색하여 질문에 답변하는 AI 에이전트입니다.

## 🚀 기능

- **기술 문서 검색**: AWS Lambda, ECS, Kubernetes 등 기술 문서 검색
- **정책 문서 검색**: 데이터 보안, 클라우드 거버넌스, IT 자산 관리 정책 검색
- **실시간 스트리밍**: 질문에 대한 실시간 응답 스트리밍
- **AWS Bedrock 통합**: Amazon Bedrock Agent Runtime 사용

## 📋 요구사항

- Python 3.11 이상
- AWS 계정 및 Bedrock 접근 권한
- Knowledge Base ID 설정

## 🛠️ 설치

### 1. uv 설치 (권장)

```bash
# uv 설치
curl -LsSf https://astral.sh/uv/install.sh | sh

# 프로젝트 클론
git clone <repository-url>
cd wbk-strands-demo

# 가상환경 생성 및 의존성 설치
uv sync
```

### 2. 기존 Python 환경 사용

```bash
# 가상환경 생성
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 또는
.venv\Scripts\activate  # Windows

# 의존성 설치
pip install -e .
```

## ⚙️ 설정

1. `config.py` 파일에서 Knowledge Base ID를 설정하세요:

```python
# Knowledge Base 설정
TECH_KB_ID = "your_tech_kb_id"
POLICY_KB_ID = "your_policy_kb_id"
AWS_REGION = "us-east-1"
```

2. AWS 자격 증명을 설정하세요:

```bash
aws configure
```

## 🚀 실행

```bash
# 직접 실행
python main.py

# 또는 uv를 사용하여 실행
uv run main.py

# 또는 설치된 스크립트로 실행
wbk-strands-demo
```

## 📁 프로젝트 구조

```
wbk-strands-demo/
├── main.py                 # 메인 실행 파일
├── agent.py               # Strands AI 에이전트 설정
├── knowledge_base_tools.py # AWS Bedrock Knowledge Base 도구
├── config.py              # 설정 파일
├── demo_data/             # 데모 데이터
│   ├── tech/              # 기술 문서
│   └── policy/            # 정책 문서
├── pyproject.toml         # 프로젝트 설정 (uv)
└── README.md              # 프로젝트 문서
```

## 🧪 개발

### 개발 의존성 설치

```bash
uv sync --extra dev
```

### 코드 포맷팅

```bash
uv run black .
uv run isort .
```

### 타입 검사

```bash
uv run mypy .
```

### 테스트 실행

```bash
uv run pytest
```

## 📝 사용 예시

```
🤖 Knowledge Base Assistant (스트리밍)
기술/정책 문서 질문해보세요! (quit 종료)

질문: AWS Lambda 함수의 메모리 설정은 어떻게 하나요?
🔍 검색 중...
💬 AWS Lambda 함수의 메모리 설정은 다음과 같이 할 수 있습니다...

질문: 데이터 보안 정책에서 암호화 요구사항은?
🔍 검색 중...
💬 데이터 보안 정책에 따른 암호화 요구사항은...
```

## 🤝 기여

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 🆘 문제 해결

### 일반적인 문제

1. **AWS 자격 증명 오류**: `aws configure`로 자격 증명을 설정하세요
2. **Knowledge Base 접근 오류**: Knowledge Base ID와 권한을 확인하세요
3. **Python 버전 오류**: Python 3.11 이상을 사용하세요

### 로그 확인

```bash
# 디버그 모드로 실행
uv run python -u main.py
``` 
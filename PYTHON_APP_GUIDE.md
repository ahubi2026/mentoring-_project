# 파이썬 Streamlit 앱 실행 가이드

## 1. 앱 개요

이 앱은 `나를 이끄는 위인멘토`를 파이썬 `Streamlit`으로 구현한 버전입니다.

주요 기능은 다음과 같습니다.

- ASLQ 기반 9문항 셀프리더십 진단
- 요인별 점수 계산
- 가장 낮은 요인 기반 위인멘토 매칭
- AI 멘토링 대화
- 실천과제 및 성찰일지
- 성장 대시보드
- 익명 연구용 CSV 다운로드

## 2. 파일 구성

```text
Mentoring
├─ app.py
├─ requirements.txt
├─ run_streamlit.ps1
└─ PYTHON_APP_GUIDE.md
```

## 3. 패키지 설치

처음 한 번만 PowerShell에서 실행합니다.

```powershell
cd "C:\Users\eyjun\OneDrive\문서\Mentoring"
python -m pip install -r requirements.txt
```

Codex 번들 파이썬을 사용할 경우 다음처럼 실행할 수 있습니다.

```powershell
& "C:\Users\eyjun\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m pip install -r requirements.txt
```

## 4. 앱 실행

PowerShell에서 다음 명령을 실행합니다.

```powershell
cd "C:\Users\eyjun\OneDrive\문서\Mentoring"
.\run_streamlit.ps1
```

또는 직접 실행할 수 있습니다.

```powershell
streamlit run app.py
```

실행 후 브라우저에서 다음 주소를 엽니다.

```text
http://127.0.0.1:8501
```

## 5. OpenAI API로 실제 AI 답변 사용하기

API 키가 없으면 앱은 기본 코칭 답변으로 동작합니다.

실제 AI 답변을 사용하려면 PowerShell에서 앱 실행 전에 다음을 설정합니다.

```powershell
$env:OPENAI_API_KEY="발급받은_API_키"
$env:OPENAI_MODEL="gpt-4.1-mini"
.\run_streamlit.ps1
```

## 6. 결과 도출

1. `진단` 탭에서 9문항에 응답합니다.
2. 현재 고민 분야와 멘토링 톤을 선택합니다.
3. `결과 계산하기`를 누릅니다.
4. `결과 리포트`에서 점수와 차트를 확인합니다.
5. `AI 멘토링 룸`에서 고민을 입력합니다.
6. `성찰 일지`에 실천 결과를 저장합니다.
7. `성장 대시보드`에서 전체 평균, 대화 수, 성찰 수를 확인합니다.
8. `익명 연구용 CSV 다운로드` 버튼으로 결과 파일을 저장합니다.

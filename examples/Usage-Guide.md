---
title: Usage Guide
tags: [guide, tutorial]
created: 2025-11-18
---

# 사용 가이드

## 기본 사용법

### 1. 템플릿 실행

Obsidian에서 Templater 명령 팔레트를 열고 (Ctrl/Cmd + P) "Template-08-Gemini-RAG"를 선택합니다.

### 2. 모델 선택

세 가지 Gemini 모델 중 하나를 선택합니다:

- **gemini-1.5-flash-latest**: 빠른 응답, 일반적인 질문에 적합
- **gemini-1.5-pro-latest**: 높은 품질, 복잡한 질문에 적합
- **gemini-2.0-flash-exp**: 최신 실험 모델

### 3. 출력 형식 선택

- **Callout**: 접을 수 있는 박스 형태로 표시
- **Markdown**: 일반 마크다운 형식으로 표시

### 4. RAG 모드 선택

#### Semantic Retrieval (권장)
- 가장 정확한 검색 결과
- 관련도 점수 제공
- 많은 파일이 있을 때 효율적

#### Context Grounding
- 빠른 실행 속도
- 간단한 구현
- 소수의 파일에 적합

## 활용 사례

### 사례 1: 프로젝트 정보 찾기

**질문**: "이 프로젝트의 주요 기술 스택은 무엇인가요?"

**예상 답변**: Project-Overview.md와 Technical-Architecture.md를 참고하여 Obsidian, Templater, Gemini API 등의 정보를 제공합니다.

### 사례 2: 아키텍처 이해

**질문**: "RAG 파이프라인은 어떻게 동작하나요?"

**예상 답변**: Technical-Architecture.md의 RAG 파이프라인 섹션을 바탕으로 단계별 설명을 제공합니다.

### 사례 3: 사용법 확인

**질문**: "어떤 Gemini 모델을 선택해야 하나요?"

**예상 답변**: Usage-Guide.md의 모델 선택 섹션을 참고하여 각 모델의 특징을 설명합니다.

## 팁과 요령

### 효과적인 질문 작성

1. **구체적으로 질문하기**: "프로젝트 정보" 대신 "프로젝트의 기술 스택"
2. **맥락 제공하기**: "어떻게 사용하나요?" 대신 "Semantic Retrieval을 어떻게 사용하나요?"
3. **키워드 활용하기**: 볼트 내 노트에 있는 용어 사용

### 최적의 결과를 위한 노트 작성

1. **명확한 제목**: 내용을 잘 설명하는 제목 사용
2. **구조화된 내용**: 헤딩, 리스트 등으로 구조화
3. **메타데이터 활용**: Frontmatter에 태그와 설명 추가
4. **충분한 컨텍스트**: 각 섹션에 충분한 설명 포함

## 제한사항

- 한 번에 처리할 수 있는 파일 수 제한 (Semantic: 30개, Context: 20개)
- API 할당량 제한
- 긴 문서는 자동으로 청크로 분할됨

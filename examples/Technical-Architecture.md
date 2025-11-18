---
title: Technical Architecture
tags: [architecture, technical]
created: 2025-11-18
---

# Technical Architecture

## 시스템 아키텍처

### RAG 파이프라인

1. **문서 수집 단계**
   - Obsidian Vault에서 마크다운 파일 수집
   - Frontmatter 제거 및 전처리

2. **인덱싱 단계**
   - 문서를 의미있는 청크로 분할
   - Gemini Semantic Retrieval API에 업로드
   - 코퍼스 생성 및 문서 추가

3. **검색 단계**
   - 사용자 질문을 쿼리로 변환
   - 시맨틱 검색으로 관련 청크 찾기
   - 관련도 점수 기반 정렬

4. **생성 단계**
   - 검색된 컨텍스트와 질문 결합
   - Gemini API로 답변 생성
   - 출처 정보 포함

## API 통합

### Gemini Semantic Retrieval API

```javascript
// 코퍼스 생성
POST /v1beta/corpora

// 문서 추가
POST /v1beta/{corpus}/documents

// 쿼리 실행
POST /v1beta/{corpus}:query
```

### Gemini GenerateContent API

```javascript
// 답변 생성
POST /v1beta/models/{model}:generateContent
```

## 데이터 플로우

```
Vault Files → Read → Clean → Chunk → Upload → Corpus
                                                  ↓
User Question → Query → Search → Relevant Chunks → Context
                                                     ↓
                                    Gemini API → Answer → Display
```

## 성능 최적화

- 파일 개수 제한 (최대 30개)
- 청크 크기 최적화 (50자 이상)
- 비동기 처리
- 코퍼스 자동 삭제로 리소스 관리
